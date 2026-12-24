import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from scipy.integrate import solve_ivp
from scipy.linalg import expm

C1, C2, C3 = 0.005, 20.0, 150.0   # J/K
R1, R2, R3 = 0.5, 1.0, 6.0        # K/W
J = np.array([
    [-1/(R1*C1), 1/(R1*C1), 0],
    [1/(R1*C2), -(1/R1 + 1/R2)/C2, 1/(R2*C2)],
    [0, 1/(R2*C3), -(1/R2 + 1/R3)/C3]])
NAMES = ["Titik panas chip", "Sekitar chip", "Bodi HP"]


@st.cache_data(show_spinner="Menghitung simulasi...")
def simulate(P, Ta, t_end, h):
    b = np.array([P/C1, 0, Ta/(R3*C3)])
    f = lambda t, y: J @ y + b
    y0 = np.full(3, float(Ta))
    y_ss = np.linalg.solve(J, -b)
    exact = lambda t: y_ss + expm(J*t) @ (y0 - y_ss)
    y_true = exact(t_end)
    error = lambda y: np.linalg.norm(y - y_true) / np.linalg.norm(y_true)

    # Euler eksplisit
    start = time.perf_counter()
    y, first = y0.copy(), [y0.copy()]
    n = int(round(t_end / h))
    with np.errstate(over="ignore", invalid="ignore"):
        for i in range(n):
            y = y + h * f(0, y)
            if i < 12:
                first.append(y)
            if not np.all(np.isfinite(y)):
                break
    elapsed = time.perf_counter() - start
    err = error(y) if np.all(np.isfinite(y)) else np.inf
    ok = err < 0.01
    rows = [["Euler", elapsed, i + 1, "Berhasil" if ok else "Gagal",
             f"{err:.2e}" if ok else "-"]]

    sols = {}
    for method in ["RK45", "Radau", "BDF", "LSODA"]:
        start = time.perf_counter()
        sol = solve_ivp(f, (0, t_end), y0, method=method, rtol=1e-6, atol=1e-9)
        rows.append([method, time.perf_counter() - start, sol.nfev,
                     "Berhasil" if sol.success else "Gagal",
                     f"{error(sol.y[:, -1]):.2e}"])
        sols[method] = (sol.t, sol.y)

    t_first = h * np.arange(len(first))
    first_exact = np.array([exact(t)[0] for t in t_first])
    table = pd.DataFrame(rows, columns=["Metode", "Waktu (detik)", "nfev",
                                        "Status", "Galat relatif akhir"])
    return table, sols, t_first, np.array(first)[:, 0], first_exact


st.set_page_config(page_title="Simulasi Suhu HP", page_icon="📱")
st.title("Simulasi Kenaikan Suhu HP Saat Bermain Game")
st.write("Model termal tiga bagian sebagai contoh sistem kaku. "
         "Semua parameter adalah asumsi simulasi, bukan hasil pengukuran HP asli.")

modes = {"Standby": 0.5, "Media sosial": 2.0, "Gaming": 5.0}
mode = st.sidebar.radio("Aktivitas", list(modes), index=2)
P = modes[mode]
Ta = st.sidebar.slider("Suhu udara (°C)", 18, 40, 25)
minutes = st.sidebar.slider("Durasi (menit)", 1, 20, 10)
h = st.sidebar.select_slider("Langkah Euler h (detik)",
                             [0.001, 0.004, 0.006, 0.01], value=0.01)

table, sols, t_first, euler_T1, exact_T1 = simulate(P, Ta, minutes * 60, h)

t, y = sols["Radau"]
for col, name, value in zip(st.columns(3), NAMES, y[:, -1]):
    col.metric(name, f"{value:.1f} °C")

fig, ax = plt.subplots(figsize=(8, 4))
for name, series in zip(NAMES, y):
    ax.plot(t / 60, series, label=name)
ax.set(xlabel="Waktu (menit)", ylabel="Suhu (°C)", title=f"Mode {mode} ({P} W)")
ax.legend()
ax.grid(True)
st.pyplot(fig)

st.subheader("Kestabilan Euler di awal simulasi")
limit = 2 / np.abs(np.linalg.eigvals(J)).max()
if table.iloc[0]["Status"] == "Gagal":
    st.error(f"Euler gagal. h = {h} detik melewati batas stabil sekitar {limit:.4f} detik.")
else:
    st.success(f"Euler stabil. h = {h} detik di bawah batas sekitar {limit:.4f} detik.")
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.plot(t_first, euler_T1, "o-", label="Euler")
ax.plot(t_first, exact_T1, "k", label="Solusi eksak")
ax.set_yscale("symlog")
ax.set(xlabel="Waktu (detik)", ylabel="T1 (°C)")
ax.legend()
ax.grid(True)
st.pyplot(fig)

st.subheader("Kinerja solver")
st.dataframe(table, hide_index=True)
st.caption("Untuk Euler, nfev sama dengan jumlah langkah sampai selesai atau meledak.")
