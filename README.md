# Syam Florist — Data Science, AI Dataset, & Business Monitoring Dashboard
**Capstone Project Asah 2026 (Dicoding & GoTo) — Tim A26-CS113**

Repositori ini memuat seluruh hasil kerja divisi **Data Science** untuk pengembangan **Sistem Katalog Digital, Asisten Rekomendasi Bunga Berbasis AI, dan Pencatatan Transaksi Penjualan Berbasis Web** bagi mitra UMKM **Syam Florist** (PT. Syam Florist Jaya Abadi — Depok, Jawa Barat).

---

## 1. Latar Belakang & Permasalahan Bisnis

Syam Florist merupakan UMKM florist yang melayani penjualan buket bunga, buket uang, karangan bunga papan, *standing flower*, dan dekorasi acara. Sebelum sistem dikembangkan, operasional toko menghadapi dua kendala utama:

1. **Respons Layanan Chat Terbatas:** Seluruh pemesanan dan pertanyaan katalog ditangani secara manual melalui WhatsApp sehingga menimbulkan antrean panjang pada jam sibuk maupun musim wisuda/sidang.
2. **Pencatatan Transaksi Manual:** Riwayat penjualan dicatat secara manual di buku tulis sehingga menyulitkan rekapitulasi omzet harian, bulanan, dan analisis produk terlaris.

**Pengguna Sasaran:**
- **Pelanggan:** Memperoleh rekomendasi produk secara otomatis berdasarkan kebutuhan acara dan anggaran.
- **Admin & Superadmin (Pemilik Toko):** Memantau indikator kinerja penjualan (KPI), produk terlaris, pola waktu ramai, dan ulasan pelanggan melalui dasbor analitik.
- **Tim Pengembang (Full-Stack & Gen AI):** Menggunakan dataset bersih, pembagian data bebas kebocoran, artefak model, dan hasil evaluasi untuk integrasi sistem.

---

## 2. Dokumentasi Notebook (`SyamFlorist_DS.ipynb`)

Seluruh alur pengolahan data, analisis bisnis (BQ1–BQ6), penyiapan dataset AI, serta eksperimen dan penyimpanan model terdokumentasi dalam satu notebook utama:

- **Tautan Notebook:** https://github.com/Asah-2026-Capstone/data_science/blob/master/SyamFlorist_DS.ipynb

### Alur Kerja di Dalam Notebook
1. **Perumusan Pertanyaan Bisnis (BQ1–BQ6):** Menetapkan fokus analisis terkait kontribusi produk & kategori (BQ1), pola hari kerja vs. akhir pekan & jam ramai operasional (BQ2), distribusi acara pembeli & cara bayar (BQ3), rentang harga katalog (BQ4), kepuasan ulasan Google Maps (BQ5), serta celah harga per kategori acara (BQ6).
2. **Data Wrangling & Anonimisasi:** Pembersihan data mentah (penanganan duplikasi, format tanggal, nilai kosong, dan penyesuaian tipe data), pelabelan sumber data (`data asli` vs. `data contoh`), serta penghapusan identitas pribadi pengulas (`author_name`, `author_link`).
3. **Exploratory Data Analysis (EDA) & Validasi Data:** Agregasi statistik dan visualisasi untuk menjawab BQ1–BQ6, disertai pengecekan konsistensi perhitungan (mengecualikan pesanan berstatus `Dibatalkan`).
4. **Penyiapan Data untuk Model AI & Data Splitting:** Pembersihan dan pelabelan 8 kategori kebutuhan acara, ekstraksi `event_tags` pada katalog produk, serta pemisahan data *train*, *validation*, dan *test* untuk mencegah kebocoran data (*data leakage*).
5. **Pengembangan, Evaluasi & Penyimpanan Model:** Pembangunan dan evaluasi model prediksi kebutuhan acara pada data uji terpisah (`data/ai_splits/teks_test.csv`) serta penyimpanan artefak model ke folder `models/` (detail eksperimen dan metrik evaluasi tersedia langsung di dalam notebook).

### Ringkasan Dataset Hasil Pengolahan

| Folder / File Dataset | Jenis & Sumber Data | Isi & Fungsi Utama | Keterbatasan Utama |
| :--- | :--- | :--- | :--- |
| `data/processed/products_catalog_clean.csv` & `catalog_recommendation_ready.csv` | Primer UMKM (catatan pemilik toko) | 31 item katalog (27 SKU produk utama dan 4 aksesori/komponen), harga dasar Rp7.500–Rp600.000, dan `event_tags` untuk katalog web serta mesin rekomendasi berbasis anggaran. | Rangkaian siap hadiah untuk Peresmian (termurah Rp250.000) dan Dukacita (termurah Rp500.000) belum tersedia di segmen ekonomis. |
| `data/processed/sales_transactions_clean.csv` | Campuran: Primer (100 baris `data asli`) & Sintetis (342 baris `data contoh`) | 442 catatan transaksi bersih (dari 448 baris mentah, 6 duplikat persis dihapus) untuk analisis produk terlaris, tren pemasukan, jam sibuk, dasbor Streamlit, dan uji laporan web. | Data primer hanya mencakup 100 transaksi (13 hari aktif) sehingga dilengkapi data simulasi yang tidak mencerminkan omzet aktual penuh toko. |
| `data/processed/customer_reviews_clean.csv` | Publik (ulasan Google Maps teranonimkan) | 51 ulasan pelanggan hingga November 2026 (37 berteks, 50 dibalas pemilik) untuk analisis kepuasan dan distribusi rating (identitas pribadi telah dihapus). | Jumlah ulasan terbatas pada 51 ulasan publik yang tersedia hingga November 2026. |
| `data/processed/image_metadata_clean.csv` | Primer UMKM (dokumentasi/Instagram) | Pemetaan nama file, kategori produk, dan metadata dimensi foto katalog untuk keselarasan tampilan web. | Pencahayaan dan sudut foto beragam sesuai dokumentasi media sosial toko. |
| `data/processed/dataset_teks_clean.csv`, `intent_eval_manual_clean.csv`, `out_of_context_questions_clean.csv`, `rec_eval_queries_clean.csv` | Dummy / Sintetis (disusun tim) | Dataset kalimat kebutuhan pelanggan (805 baris mentah menjadi **788 baris bersih**) untuk klasifikasi 8 acara (`/predict-need`), uji pertanyaan di luar konteks (OOC), dan evaluasi relevansi rekomendasi. | Pola kalimat masih lebih terstruktur dibanding percakapan bebas atau salah ketik ekstrem di lapangan. |
| `data/ai_splits/` (`teks_train.csv`, `teks_val.csv`, `teks_test.csv`) | Hasil *split* dari `dataset_teks_clean.csv` | Pembagian data latih, validasi, dan uji yang terisolasi untuk mencegah kebocoran data (*data leakage*). | Cakupan mengikuti hasil pembagian `dataset_teks_clean.csv`; rincian rasio dan jumlah baris tersedia di dalam notebook. |

### Kamus Data (*Data Dictionary*)

**`sales_transactions_clean.csv`** *(kolom utama analisis & dasbor)*:

| Kolom | Tipe Data | Deskripsi Singkat |
| :--- | :--- | :--- |
| `transaction_id` | String | ID unik setiap transaksi. |
| `transaction_datetime` | Datetime | Tanggal dan jam transaksi (WIB). |
| `date` | Date | Tanggal transaksi tanpa komponen jam (untuk filter & agregasi harian). |
| `total_price` | Numerik | Nilai total transaksi dalam Rupiah (Rp). |
| `category` | String | Kategori utama produk (`Buket`, `Bunga Potong`, `Aksesori`, dll.). |
| `product_group` | String | Pengelompokan produk lebih rinci (`Buket`, `Mawar`, `Lily`, `Bunga Potong Mix`, `Matahari`, `Daun Ruskus`, dll.). |
| `event_category` | String | Jenis acara pembeli (`Umum`, `Wisuda`, `Ulang Tahun`, `Romantis`, `Sidang`, dll.). |
| `payment_method` | String | Cara pembayaran (`QRIS`, `Tunai`, `Tidak Tercatat`). |
| `payment_status` | String | Status pembayaran (`Lunas`, `DP`, `Dibatalkan`). |
| `data_label` | String | Penanda sumber data (`data asli` atau `data contoh`). |

**`products_catalog_clean.csv`** *(kolom utama katalog & dasbor)*:

| Kolom | Tipe Data | Deskripsi Singkat |
| :--- | :--- | :--- |
| `product_id` | String | ID unik item katalog. |
| `product_name` | String | Nama produk atau komponen/aksesori. |
| `category` | String | Kategori produk. |
| `item_type` | String | Tipe item (`product` untuk produk utama vs. komponen/*add-on*). |
| `price` | Numerik | Harga dasar item dalam Rupiah (Rp). |
| `event_tags` | String | Tag kecocokan 8 kategori kebutuhan acara. |

**`customer_reviews_clean.csv`** *(kolom utama ulasan & dasbor)*:

| Kolom | Tipe Data | Deskripsi Singkat |
| :--- | :--- | :--- |
| `review_rating` | Numerik | Skor rating ulasan Google Maps (skala 1–5). |
| `sentiment_label` | String | Label sentimen ulasan (`Positif`, `Netral`, `Negatif`). |

*(Skema kolom lengkap seluruh dataset olahan lainnya dapat dilihat langsung pada sel inspeksi data di `SyamFlorist_DS.ipynb`.)*

### Ringkasan Temuan Analisis Utama (BQ1–BQ6)
Pada **Catatan Asli Toko Syam Florist** (100 pesanan berhasil berstatus `Lunas`, **13 hari aktif** pada periode **20 Oktober – 3 November 2026**, dengan transaksi `Dibatalkan` otomatis dikecualikan) serta **51 ulasan publik Google Maps**:

- **Total Pemasukan & Nilai Pesanan:** **Rp8.170.000** dari 100 pesanan berhasil (rata-rata belanja **Rp81.700/pesanan**).
- **BQ1 — Produk & Kategori:** Kategori **Buket** menyumbang pemasukan terbesar yaitu **Rp4.875.000 (59,67%)** dari **44 pesanan** (rata-rata Rp110.795/pesanan). Dari sisi jumlah pesanan, terbanyak adalah **Bunga Potong** sebanyak **55 pesanan** (Rp2.995.000 / 36,66%; didominasi Mawar 35 transaksi, diikuti Lily 9, Bunga Potong Mix 7, Matahari 4), disusul **Aksesori** (*Daun Ruskus*, 1 pesanan / Rp300.000 / 3,67%).
- **BQ2 — Pola Hari & Jam Ramai:** Rata-rata **akhir pekan (Jumat–Minggu)** mencapai **9,33 pesanan/hari** dan **Rp800.000/hari** (56 pesanan / 6 hari aktif), lebih tinggi **+48,5%** volume/hari dan **+66,2%** omzet/hari dibanding **hari kerja (Senin–Kamis)** (**6,29 pesanan/hari** dan **Rp481.429/hari**; 44 pesanan / 7 hari aktif). Pemasukan harian tertinggi tercatat pada **1 November 2026** (di atas Rp1,5 juta). Pada jam operasional 09.00–19.00 WIB, puncak *jumlah pesanan* terjadi pukul **09.00 & 13.00 WIB** (10 pesanan/jam), sedangkan puncak *omzet* terjadi pukul **14.00 WIB** (**Rp1.215.000**; rentang 14.00–16.00 WIB menyumbang Rp3.000.000 / 36,72%).
- **BQ3 — Acara Pembeli & Cara Bayar:** Berdasarkan *jumlah pesanan*, tertinggi adalah **Umum** (33), diikuti **Wisuda** (28), **Ulang Tahun** (14), **Romantis** (13), dan **Sidang** (12). Berdasarkan *omzet*, **Wisuda** (Rp4.365.000 / 53,43%) dan **Sidang** (Rp1.160.000 / 14,20%) bila digabung menyumbang **67,63% omzet (Rp5.525.000)** dari 40% pesanan. Pembayaran didominasi **QRIS (58%)**, **Tunai (41%)**, dan **Tidak Tercatat (1%)** sesuai kebijakan toko tanpa transfer bank.
- **BQ4 & BQ6 — Harga Katalog & Cakupan Acara:** Dari 27 SKU produk utama, **20 SKU (74,07%)** berada di segmen `≤ Rp50.000`, 0 SKU di `Rp51.000–100.000`, 2 SKU (7,41%) di `Rp101.000–200.000`, 3 SKU (11,11%) di `Rp201.000–500.000`, dan 2 SKU (7,41%) di `> Rp500.000`. Seluruh 8 kategori acara memiliki opsi mulai Rp7.500 (termasuk Bunga Potong), namun pada **rangkaian siap hadiah** terdapat **7 celah kosong** di segmen terjangkau untuk **Peresmian** (termurah Rp250.000) dan **Dukacita** (termurah Rp500.000).
- **BQ5 — Penilaian Pelanggan:** Rata-rata rating Google Maps mencapai **4,76 / 5,0** (**48 bintang 5 = 94,12%**, **3 bintang 1 = 5,88%**). Keluhan bintang 1 menyoroti pengemasan/kesesuaian hasil, kualitas kesegaran bunga & pendampingan staf baru, serta komunikasi/konfirmasi pengiriman.
- **Rekomendasi Operasional:** Memprioritaskan stok bunga segar (khususnya Mawar) dan *wrapping* untuk kategori Buket menjelang akhir pekan; mengoptimalkan asisten rekomendasi otomatis saat jam sibuk dan akhir pekan; mempertahankan **QRIS** sebagai kanal pembayaran digital utama; serta menjaga standar *packing*, pendampingan staf baru, dan kecepatan konfirmasi pengiriman. Evaluasi pengadaan jangka panjang perlu ditinjau ulang setelah data transaksi harian terkumpul lebih panjang lewat sistem web.

---

## 3. Dasbor Web (Business Monitoring Dashboard)

Dasbor analitik interaktif (**Laporan & Pantauan Penjualan — Syam Florist**) berbasis **Streamlit** dan **Plotly** untuk memvisualisasikan performa penjualan, pola waktu ramai pembeli, distribusi acara & cara bayar, serta penilaian pelanggan secara visual.

- **Tautan Dasbor Publik:** https://syamflorist-dashboard.streamlit.app/

### Fitur Utama Dasbor
1. **5 Kartu KPI Utama:** Menampilkan *Total Pemasukan*, *Pesanan Berhasil*, *Rata-rata Belanja Pelanggan*, *Kategori Omzet Tertinggi*, dan *Rating Google Maps* dengan pengecualian otomatis untuk transaksi berstatus `Dibatalkan`.
2. **4 Tab Analisis Interaktif:**
   - *Produk Terlaris & Pemasukan:* Grafik pemasukan *Harian* / *Bulanan*, pemasukan berdasarkan jenis produk (*Buket*, *Bunga Potong*, *Aksesori*), kotak *Ringkasan & Saran Produk* (membedakan kategori omzet tertinggi dan jumlah pesanan terbanyak), serta panel *Lihat Rincian Daftar Transaksi*.
   - *Hari & Jam Ramai Pembeli:* Perbandingan penjualan **Hari Kerja vs. Akhir Pekan** (lengkap dengan jumlah hari aktif serta rata-rata pesanan dan pemasukan per hari) serta grafik area jam pemesanan WIB yang memisahkan puncak jumlah pesanan dan puncak omzet.
   - *Acara Pembeli & Cara Bayar:* Distribusi pemasukan dan jumlah pesanan berdasarkan jenis acara (membedakan acara terbanyak berdasarkan volume dan penyumbang omzet tertinggi) serta proporsi cara pembayaran selaras kebijakan toko (*QRIS* & *Tunai*).
   - *Daftar Harga & Penilaian Pembeli:* *Box plot* rentang harga produk utama per kategori, sebaran sentimen ulasan Google Maps, saran tindak lanjut dari ulasan bintang 1, serta tabel katalog harga lengkap.
3. **Filter Laporan Penjualan (Sidebar):** Mendukung pemilihan *Sumber Data Penjualan* (bawaan: *Catatan Asli Toko Syam Florist*, terpisah dari data simulasi), *Rentang Tanggal Transaksi*, *Jenis Acara Pembeli*, dan *Cara Pembayaran*.
4. **Tambah Catatan Transaksi Mandiri (Sidebar):** Mendukung unggah file transaksi baru (`.csv` atau `.xlsx`, maks. 200 MB) lengkap dengan tombol *Unduh Contoh Format CSV* (sudah mencakup kolom `category` dengan *fallback* otomatis dari `product_group` bila kosong) serta opsi *Gabungkan dengan Catatan Utama* atau *Tampilkan Hanya File Unggahan*.

### Struktur Folder Dasbor
```text
dashboard/
├── app_dashboard.py      # Kode utama aplikasi dasbor Streamlit & visualisasi Plotly
├── logo.png              # Aset logo PT. Syam Florist Jaya Abadi
└── requirements.txt      # Daftar pustaka Python (streamlit, pandas, numpy, plotly, openpyxl)
```

### Cara Menjalankan Dasbor Secara Lokal
1. Masuk ke direktori `dashboard/`:
   ```bash
   cd dashboard
   ```
2. Pasang pustaka yang diperlukan:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi Streamlit:
   ```bash
   streamlit run app_dashboard.py
   ```
4. Buka peramban (*browser*) pada alamat `http://localhost:8501`.