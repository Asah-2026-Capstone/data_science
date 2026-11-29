# Syam Florist — Data Science, AI Dataset, & Business Monitoring Dashboard
**Capstone Project Asah 2026 (Dicoding & GoTo) — Tim A26-CS113**

Repositori ini memuat seluruh hasil kerja divisi **Data Science** untuk pengembangan **Sistem Katalog Digital, Asisten Rekomendasi Bunga Berbasis AI, dan Pencatatan Transaksi Penjualan Berbasis Web** bagi mitra UMKM **Syam Florist** (Depok, Jawa Barat).

---

## 1. Latar Belakang & Permasalahan Bisnis
Syam Florist merupakan UMKM florist yang melayani penjualan buket bunga, buket uang, karangan bunga papan, *standing flower*, dan dekorasi acara. Sebelum sistem dikembangkan, operasional toko menghadapi tiga kendala utama:
1. **Respons Layanan Chat Terbatas:** Seluruh pemesanan dan pertanyaan katalog ditangani secara manual melalui WhatsApp sehingga menimbulkan antrean panjang pada jam sibuk maupun musim wisuda/sidang.
2. **Pencatatan Transaksi Manual:** Riwayat penjualan dicatat secara manual di buku tulis sehingga menyulitkan rekapitulasi omzet harian, bulanan, dan analisis produk terlaris.


**Pengguna Sasaran:**
* **Pelanggan:** Memperoleh rekomendasi produk secara otomatis berdasarkan kebutuhan acara dan anggaran.
* **Admin & Superadmin (Pemilik Toko):** Memantau indikator kinerja penjualan (KPI), produk terlaris, dan ulasan pelanggan melalui dasbor analitik.
* **Tim Pengembang (Full-Stack & Gen AI):** Menggunakan dataset bersih, pembagian data bebas kebocoran, model *baseline*, dan kontrak API untuk integrasi sistem.

---

## 2. Struktur Repositori

```text
├── .gitignore                        # Pengecualian data mentah (PII) & aset biner besar
├── README.md                         # Dokumentasi utama proyek Data Science
├── notebooks/
│   └── SyamFlorist_DS.ipynb          # Notebook lengkap: Wrangling, EDA, Split, Model, & Audit
├── data/
│   ├── processed/                    # Dataset bersih, ringkasan KPI, & hasil evaluasi model
│   └── ai_splits/                    # Pembagian data latih, validasi, & uji bebas kebocoran
├── models/
│   ├── syamflorist_intent_model.joblib       # Artefak model klasifikasi kebutuhan acara
│   ├── syamflorist_recommender.joblib        # Artefak mesin rekomendasi produk katalog
│   ├── model_integration_contract.json       # Contoh payload & response endpoint /predict-need
│   └── confusion_matrix_nb_vs_lr.png         # Visualisasi perbandingan Confusion Matrix
└── dashboard/
    ├── app_dashboard.py              # Aplikasi dasbor monitoring bisnis (Streamlit)
    └── requirements.txt              # Daftar pustaka Python untuk menjalankan dasbor