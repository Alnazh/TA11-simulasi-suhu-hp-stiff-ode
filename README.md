# SuhuHP - Simulasi Kenaikan Suhu HP Saat Bermain Game

![Python](https://img.shields.io/badge/Python-3-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?style=flat-square&logo=streamlit)
![SciPy](https://img.shields.io/badge/SciPy-solve__ivp-8CAAE6?style=flat-square&logo=scipy)

Aplikasi web berbasis Streamlit untuk mensimulasikan **kenaikan suhu HP** sebagai sistem persamaan diferensial kaku (*stiff ODE*). Proyek ini membandingkan Euler eksplisit, RK45, Radau, BDF, dan LSODA. Proyek ini adalah Tugas Akhir 11 (TA-11) mata kuliah Pemodelan dan Simulasi.

---

## Fitur Aplikasi

- **Pilihan Aktivitas** - standby (0,5 W), media sosial (2 W), dan gaming (5 W)
- **Pengaturan Simulasi** - suhu udara 18-40 °C, durasi 1-20 menit, dan langkah waktu Euler
- **Grafik Suhu** - suhu titik panas chip, komponen sekitar chip, dan bodi HP
- **Uji Kestabilan** - perbandingan Euler dengan solusi eksak di awal simulasi
- **Tabel Kinerja** - waktu komputasi, nfev, status, dan galat relatif tiap solver

---

## Teknologi

| Komponen | Teknologi |
|---|---|
| Antarmuka web | Streamlit |
| Solver numerik | SciPy (`solve_ivp`, `expm`), NumPy |
| Data dan visualisasi | Pandas, Matplotlib |

Proyek ini tidak memakai dataset. Semua masukan berupa parameter simulasi.

---

## Model Matematika

$$C_1\frac{dT_1}{dt}=P-\frac{T_1-T_2}{R_1}$$

$$C_2\frac{dT_2}{dt}=\frac{T_1-T_2}{R_1}-\frac{T_2-T_3}{R_2}$$

$$C_3\frac{dT_3}{dt}=\frac{T_2-T_3}{R_2}-\frac{T_3-T_a}{R_3}$$

| Bagian | Kapasitas termal (J/K) | Hambatan termal (K/W) |
|---|---|---|
| T1, titik panas chip | 0,005 | 0,5 |
| T2, komponen sekitar chip | 20 | 1 |
| T3, bodi HP | 150 | 6 |

Parameter di atas adalah **asumsi simulasi**, bukan hasil pengukuran HP asli.

---

## Hasil Utama

Mode gaming, suhu awal 25 °C, durasi 600 detik. Rasio kekakuan sekitar 4,09 × 10⁵.

| Metode | nfev | Status |
|---|---|---|
| Euler (h = 0,01) | 641 | Gagal (meledak di t = 6,41 detik) |
| RK45 | 507.614 | Berhasil |
| Radau | 386 | Berhasil |
| BDF | 260 | Berhasil |
| LSODA | 238 | Berhasil |

Angka diambil dari notebook. Nilai di aplikasi web bisa sedikit berbeda.

---

## Instalasi Lokal

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Notebook `Simulasi_Suhu_HP_Stiff_ODE.ipynb` bisa dibuka di Jupyter atau Google Colab.

---

## Struktur Project

```
suhu-hp-stiff-ode/
├── app.py                               # Aplikasi Streamlit
├── Simulasi_Suhu_HP_Stiff_ODE.ipynb     # Analisis dan eksperimen
├── requirements.txt                     # Daftar dependensi
├── README.md
└── .gitignore
```

---

## Cara Penggunaan

1. Pilih aktivitas HP di panel samping
2. Atur suhu udara dan durasi simulasi
3. Ubah langkah Euler dari 0,01 ke 0,001 detik untuk melihat perbedaan gagal dan stabil
4. Bandingkan kinerja solver pada tabel di bagian bawah
