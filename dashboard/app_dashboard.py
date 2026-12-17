import os
import pandas as pd
import streamlit as st
import plotly.express as px

# ==============================================================================
# DETEKSI OTOMATIS FOLDER DATA & FILE LOGO
# ==============================================================================
def resolve_processed_dir() -> str:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(current_dir, "data", "processed"),
        os.path.abspath(os.path.join(current_dir, "..", "data", "processed")),
        os.path.join(os.getcwd(), "data", "processed"),
    ]
    for path in candidates:
        if os.path.isdir(path):
            return path
    raise FileNotFoundError(
        "Folder 'data/processed/' tidak ditemukan. Pastikan struktur folder berisi 'data/processed/'."
    )

def resolve_logo_path():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(current_dir, "logo.png"),
        os.path.join(current_dir, "assets", "logo.png"),
        os.path.abspath(os.path.join(current_dir, "..", "logo.png")),
        os.path.join(os.getcwd(), "logo.png"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None

PROCESSED_DIR = resolve_processed_dir()
LOGO_PATH = resolve_logo_path()

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="Syam Florist — Laporan & Pantauan Penjualan",
    page_icon=LOGO_PATH if LOGO_PATH else "💐",
    layout="wide",
    initial_sidebar_state="expanded",
)

def format_idr(value: float) -> str:
    if value is None or pd.isna(value) or value == 0:
        return "Rp0"
    return f"Rp{int(round(value)):,}".replace(",", ".")

# ==============================================================================
# PEMUATAN DATASET BERSIH
# ==============================================================================
@st.cache_data
def load_base_datasets(processed_dir: str):
    df_sales = pd.read_csv(os.path.join(processed_dir, "sales_transactions_clean.csv"))
    df_catalog = pd.read_csv(os.path.join(processed_dir, "products_catalog_clean.csv"))
    df_reviews = pd.read_csv(os.path.join(processed_dir, "customer_reviews_clean.csv"))

    df_sales["transaction_datetime"] = pd.to_datetime(df_sales["transaction_datetime"], errors="coerce")
    df_sales["date"] = pd.to_datetime(df_sales["date"], errors="coerce").dt.date
    df_sales["total_price"] = pd.to_numeric(df_sales["total_price"], errors="coerce").fillna(0)
    return df_sales, df_catalog, df_reviews

df_sales_base, df_catalog_base, df_reviews_base = load_base_datasets(PROCESSED_DIR)

# ==============================================================================
# SIDEBAR: IDENTITAS TOKO, PEMBARUAN DATA, & FILTER INTERAKTIF
# ==============================================================================
if LOGO_PATH:
    sb_left, sb_mid, sb_right = st.sidebar.columns([1, 2.2, 1])
    with sb_mid:
        st.image(LOGO_PATH, use_container_width=True)

st.sidebar.markdown(
    "<h2 style='text-align: center; margin-bottom: 0;'>Syam Florist</h2>"
    "<p style='text-align: center; font-size: 0.85rem; color: gray; margin-top: 2px;'>"
    "PT. Syam Florist Jaya Abadi<br>Laporan & Pantauan Penjualan</p>",
    unsafe_allow_html=True,
)
st.sidebar.markdown("---")

st.sidebar.subheader("1. Tambah Catatan Transaksi")
uploaded_file = st.sidebar.file_uploader(
    "Unggah File CSV / Excel Baru",
    type=["csv", "xlsx"],
    help="Unggah file catatan transaksi baru untuk memperbarui ringkasan penjualan.",
)

sample_template = pd.DataFrame({
    "transaction_id": ["TRX-NEW-001", "TRX-NEW-002"],
    "transaction_datetime": ["2026-12-01 11:15:00", "2026-12-05 16:30:00"],
    "total_price": [150000, 250000],
    "payment_method": ["QRIS", "Tunai"],
    "payment_status": ["Lunas", "DP"],
    "category": ["Buket", "Karangan Papan"],
    "product_group": ["Buket", "Karangan Papan"],
    "event_category": ["Wisuda", "Peresmian"],
    "data_label": ["data asli", "data asli"],
})
st.sidebar.download_button(
    label="Unduh Contoh Format CSV",
    data=sample_template.to_csv(index=False).encode("utf-8"),
    file_name="template_transaksi_syamflorist.csv",
    mime="text/csv",
)

upload_mode = st.sidebar.radio(
    "Pilihan Tampilan File Unggahan",
    options=["Gabungkan dengan Catatan Utama", "Tampilkan Hanya File Unggahan"],
    index=0,
    disabled=(uploaded_file is None),
)

df_sales_active = df_sales_base.copy()

if uploaded_file is not None:
    try:
        df_up = pd.read_csv(uploaded_file) if uploaded_file.name.endswith(".csv") else pd.read_excel(uploaded_file)
        required_cols = {"transaction_id", "transaction_datetime", "total_price", "payment_status"}
        missing_cols = required_cols - set(df_up.columns)

        if missing_cols:
            st.sidebar.error(f"Kolom wajib belum lengkap: {sorted(missing_cols)}")
        else:
            df_up["transaction_datetime"] = pd.to_datetime(df_up["transaction_datetime"], errors="coerce")
            df_up["date"] = df_up["transaction_datetime"].dt.date
            df_up["total_price"] = pd.to_numeric(df_up["total_price"], errors="coerce").fillna(0)

            defaults = {
                "payment_method": "QRIS",
                "product_group": "Buket",
                "event_category": "Umum",
                "data_label": "data asli",
            }
            for col_name, default_val in defaults.items():
                if col_name not in df_up.columns:
                    df_up[col_name] = default_val

            if "category" not in df_up.columns:
                df_up["category"] = df_up["product_group"]
            else:
                df_up["category"] = df_up["category"].fillna(df_up["product_group"])

            if upload_mode == "Tampilkan Hanya File Unggahan":
                df_sales_active = df_up
            else:
                df_sales_active = pd.concat([df_sales_base, df_up], ignore_index=True).drop_duplicates(
                    subset=["transaction_id"], keep="last"
                )
            st.sidebar.success(f"Berhasil memuat {len(df_up)} catatan transaksi!")
    except Exception as exc:
        st.sidebar.error(f"Gagal membaca file unggahan: {exc}")

st.sidebar.markdown("---")
st.sidebar.subheader("2. Filter Laporan Penjualan")

source_filter = st.sidebar.selectbox(
    "Pilih Sumber Data Penjualan",
    options=[
        "Catatan Asli Toko Syam Florist",
        "Semua Data (Catatan Asli + Simulasi)",
        "Hanya Data Simulasi",
    ],
    index=0,
)

if source_filter == "Catatan Asli Toko Syam Florist":
    df_filtered = df_sales_active[df_sales_active["data_label"] == "data asli"].copy()
elif source_filter == "Hanya Data Simulasi":
    df_filtered = df_sales_active[df_sales_active["data_label"] == "data contoh"].copy()
else:
    df_filtered = df_sales_active.copy()

valid_dates = df_filtered["date"].dropna()
min_date = valid_dates.min() if len(valid_dates) > 0 else pd.Timestamp.today().date()
max_date = valid_dates.max() if len(valid_dates) > 0 else pd.Timestamp.today().date()

date_range = st.sidebar.date_input("Rentang Tanggal Transaksi", value=(min_date, max_date))

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, tuple) and len(date_range) == 1:
    start_date = end_date = date_range[0]
else:
    start_date = end_date = date_range

df_filtered = df_filtered[
    (df_filtered["date"] >= start_date) & (df_filtered["date"] <= end_date)
].copy()

all_events = sorted(df_sales_active["event_category"].dropna().unique().tolist())
selected_events = st.sidebar.multiselect("Jenis Acara Pembeli", options=all_events, default=all_events)

all_payments = sorted(df_sales_active["payment_method"].dropna().unique().tolist())
selected_payments = st.sidebar.multiselect("Cara Pembayaran", options=all_payments, default=all_payments)

df_filtered = df_filtered[
    df_filtered["event_category"].isin(selected_events)
    & df_filtered["payment_method"].isin(selected_payments)
].copy()

# Pesanan berstatus 'Dibatalkan' dikecualikan otomatis dari perhitungan pemasukan
df_valid = df_filtered[df_filtered["payment_status"] != "Dibatalkan"].copy()

# Fitur waktu untuk memetakan hari ramai & jam sibuk toko
if len(df_valid) > 0:
    df_valid["hour"] = df_valid["transaction_datetime"].dt.hour
    df_valid["day_segment"] = df_valid["transaction_datetime"].dt.dayofweek.apply(
        lambda d: "Akhir Pekan (Jumat–Minggu)" if d in [4, 5, 6] else "Hari Kerja (Senin–Kamis)"
    )

# ==============================================================================
# HEADER UTAMA & KARTU RINGKASAN PENJUALAN
# ==============================================================================
if LOGO_PATH:
    hdr_logo, hdr_text = st.columns([0.09, 0.91], vertical_alignment="center")
    with hdr_logo:
        st.image(LOGO_PATH, use_container_width=True)
    with hdr_text:
        st.title("Laporan & Pantauan Penjualan — Syam Florist")
        st.markdown(
            f"**Data Ditampilkan:** `{source_filter}` | "
            f"**Periode:** `{start_date}` s.d. `{end_date}` | "
            f"**Catatan:** Pesanan `Dibatalkan` otomatis tidak dihitung"
        )
else:
    st.title("💐 Laporan & Pantauan Penjualan — Syam Florist")
    st.markdown(
        f"**Data Ditampilkan:** `{source_filter}` | "
        f"**Periode:** `{start_date}` s.d. `{end_date}` | "
        f"**Catatan:** Pesanan `Dibatalkan` otomatis tidak dihitung"
    )

total_revenue = float(df_valid["total_price"].sum()) if len(df_valid) > 0 else 0.0
total_tx = int(len(df_valid))
avg_order = float(df_valid["total_price"].mean()) if total_tx > 0 else 0.0

prod_col = "category" if "category" in df_valid.columns else "product_group"
top_product = (
    df_valid.groupby(prod_col)["total_price"].sum().idxmax()
    if (total_tx > 0 and df_valid[prod_col].notna().any())
    else "-"
)

avg_rating = round(float(df_reviews_base["review_rating"].mean()), 2) if len(df_reviews_base) > 0 else 0.0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Pemasukan", format_idr(total_revenue))
k2.metric("Pesanan Berhasil", f"{total_tx:,} pesanan")
k3.metric("Rata-rata Belanja Pelanggan", format_idr(avg_order))
k4.metric("Kategori Omzet Tertinggi", str(top_product))
k5.metric("Rating Google Maps", f"{avg_rating} / 5.0 ({len(df_reviews_base)} ulasan)")

st.markdown("---")

# ==============================================================================
# TABS GRAFIK & RINGKASAN PRAKTIS UNTUK TOKO
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📦 Produk Terlaris & Pemasukan",
    "⏰ Hari & Jam Ramai Pembeli",
    "🎉 Acara Pembeli & Cara Bayar",
    "🏷️ Daftar Harga & Penilaian Pembeli",
])

# ------------------------------------------------------------------------------
# TAB 1: PRODUK TERLARIS & PEMASUKAN HARIAN/BULANAN
# ------------------------------------------------------------------------------
with tab1:
    if total_tx == 0:
        st.info(
            f"Belum ada catatan pesanan pada tanggal **{start_date} s.d. {end_date}** "
            f"(Total Pemasukan: **Rp0**). Silakan pilih rentang tanggal lain di menu samping."
        )
    else:
        col_left, col_right = st.columns([1.35, 1])

        with col_left:
            granularity = st.radio("Tampilan Grafik Pemasukan", options=["Harian", "Bulanan"], horizontal=True)
            if granularity == "Harian":
                trend_df = (
                    df_valid.groupby("date", as_index=False)
                    .agg(omzet=("total_price", "sum"), transaksi=("transaction_id", "count"))
                    .sort_values("date")
                )
                fig_trend = px.bar(
                    trend_df,
                    x="date",
                    y="omzet",
                    hover_data=["transaksi"],
                    title="Grafik Pemasukan Harian Syam Florist",
                    labels={"date": "Tanggal", "omzet": "Pemasukan (Rp)", "transaksi": "Jumlah Pesanan"},
                    color_discrete_sequence=["#1B5E20"],
                )
            else:
                df_valid["month_str"] = df_valid["transaction_datetime"].dt.to_period("M").astype(str)
                trend_df = (
                    df_valid.groupby("month_str", as_index=False)
                    .agg(omzet=("total_price", "sum"), transaksi=("transaction_id", "count"))
                    .sort_values("month_str")
                )
                fig_trend = px.bar(
                    trend_df,
                    x="month_str",
                    y="omzet",
                    hover_data=["transaksi"],
                    title="Grafik Pemasukan Bulanan Syam Florist",
                    labels={"month_str": "Bulan", "omzet": "Pemasukan (Rp)", "transaksi": "Jumlah Pesanan"},
                    color_discrete_sequence=["#1565C0"],
                )
            st.plotly_chart(fig_trend, use_container_width=True)

        with col_right:
            prod_df = (
                df_valid.groupby(prod_col, as_index=False)
                .agg(omzet=("total_price", "sum"), transaksi=("transaction_id", "count"))
                .sort_values("omzet", ascending=True)
            )
            fig_prod = px.bar(
                prod_df,
                x="omzet",
                y=prod_col,
                orientation="h",
                hover_data=["transaksi"],
                title="Pemasukan Berdasarkan Jenis Produk",
                labels={"omzet": "Total Pemasukan (Rp)", prod_col: "Jenis Produk", "transaksi": "Jumlah Pesanan"},
                color_discrete_sequence=["#AD1457"],
            )
            st.plotly_chart(fig_prod, use_container_width=True)

        top_row = prod_df.iloc[-1]
        top_vol_row = prod_df.sort_values("transaksi", ascending=False).iloc[0]
        share_pct = (top_row["omzet"] / total_revenue * 100) if total_revenue > 0 else 0
        vol_note = (
            f", sementara kategori dengan **jumlah pesanan terbanyak** adalah **{top_vol_row[prod_col]}** "
            f"(**{int(top_vol_row['transaksi'])} pesanan**)"
            if top_vol_row[prod_col] != top_row[prod_col]
            else ""
        )
        st.info(
            f"💡 **Ringkasan & Saran Produk:**\n\n"
            f"* **Kategori Penyumbang Terbesar:** Pada periode yang dipilih, kategori **{top_row[prod_col]}** menghasilkan pemasukan terbesar yaitu "
            f"**{format_idr(top_row['omzet'])}** ({share_pct:.1f}% dari total pemasukan, sebanyak **{int(top_row['transaksi'])} pesanan**){vol_note}.\n"
            f"* **Saran untuk Toko:** Pastikan stok bunga segar dan kertas pembungkus (*wrapping*) untuk kategori **{top_row[prod_col]}** "
            f"selalu dilebihkan agar tidak kehabisan saat pesanan sedang ramai."
        )

        with st.expander("Lihat Rincian Daftar Transaksi"):
            display_cols = [
                c for c in [
                    "transaction_id", "transaction_datetime", prod_col,
                    "event_category", "total_price", "payment_method", "payment_status", "data_label"
                ] if c in df_filtered.columns
            ]
            st.dataframe(
                df_filtered[display_cols].sort_values("transaction_datetime", ascending=False),
                use_container_width=True,
            )

# ------------------------------------------------------------------------------
# TAB 2: HARI & JAM RAMAI PEMBELI
# ------------------------------------------------------------------------------
with tab2:
    if total_tx == 0:
        st.info("Belum ada catatan pesanan pada pilihan filter saat ini (Total Pemasukan: Rp0).")
    else:
        t2_left, t2_right = st.columns(2)

        with t2_left:
            seg_df = (
                df_valid.groupby("day_segment", as_index=False)
                .agg(
                    transaksi=("transaction_id", "count"),
                    omzet=("total_price", "sum"),
                    hari=("date", "nunique"),
                )
            )
            seg_df["avg_trx_hari"] = (seg_df["transaksi"] / seg_df["hari"]).round(2)
            seg_df["avg_omzet_hari"] = (seg_df["omzet"] / seg_df["hari"]).round(0)
            fig_seg = px.bar(
                seg_df,
                x="day_segment",
                y="omzet",
                color="day_segment",
                text="transaksi",
                hover_data=["hari", "avg_trx_hari", "avg_omzet_hari"],
                title="Perbandingan Penjualan Hari Kerja vs. Akhir Pekan",
                labels={
                    "day_segment": "Kelompok Hari",
                    "omzet": "Total Pemasukan (Rp)",
                    "transaksi": "Jumlah Pesanan",
                    "hari": "Jumlah Hari Aktif",
                    "avg_trx_hari": "Rata-rata Pesanan/Hari",
                    "avg_omzet_hari": "Rata-rata Pemasukan/Hari (Rp)",
                },
                color_discrete_map={
                    "Akhir Pekan (Jumat–Minggu)": "#00695C",
                    "Hari Kerja (Senin–Kamis)": "#5C6BC0",
                },
            )
            fig_seg.update_traces(texttemplate="%{text} pesanan", textposition="outside")
            st.plotly_chart(fig_seg, use_container_width=True)

        with t2_right:
            hour_df = (
                df_valid.dropna(subset=["hour"])
                .groupby("hour", as_index=False)
                .agg(transaksi=("transaction_id", "count"), omzet=("total_price", "sum"))
                .sort_values("hour")
            )
            fig_hour = px.area(
                hour_df,
                x="hour",
                y="transaksi",
                markers=True,
                hover_data=["omzet"],
                title="Jam Paling Ramai Pembeli (WIB)",
                labels={"hour": "Jam Pemesanan (00–23 WIB)", "transaksi": "Jumlah Pesanan", "omzet": "Total Pemasukan (Rp)"},
                color_discrete_sequence=["#EF6C00"],
            )
            st.plotly_chart(fig_hour, use_container_width=True)

        if len(hour_df) > 0:
            max_trx = int(hour_df["transaksi"].max())
            peak_trx_hours = hour_df.loc[hour_df["transaksi"] == max_trx, "hour"].astype(int).tolist()
            peak_trx_str = ", ".join(f"{h:02d}.00" for h in peak_trx_hours)
            peak_omz_row = hour_df.loc[hour_df["omzet"].idxmax()]
            peak_omz_hour = int(peak_omz_row["hour"])
            peak_omz_val = float(peak_omz_row["omzet"])
            hr_min, hr_max = int(hour_df["hour"].min()), int(hour_df["hour"].max())
        else:
            max_trx, peak_trx_str, peak_omz_hour, peak_omz_val, hr_min, hr_max = 0, "-", 12, 0.0, 9, 19

        seg_summary_line = ""
        if len(seg_df) == 2:
            we_row = seg_df[seg_df["day_segment"] == "Akhir Pekan (Jumat–Minggu)"].iloc[0]
            wd_row = seg_df[seg_df["day_segment"] == "Hari Kerja (Senin–Kamis)"].iloc[0]
            seg_summary_line = (
                f"* **Rata-rata Harian (Akhir Pekan vs. Hari Kerja):** Akhir pekan rata-rata **{we_row['avg_trx_hari']:.2f} pesanan/hari** "
                f"(**{format_idr(we_row['avg_omzet_hari'])}/hari**), sedangkan hari kerja rata-rata **{wd_row['avg_trx_hari']:.2f} pesanan/hari** "
                f"(**{format_idr(wd_row['avg_omzet_hari'])}/hari**).\n"
            )

        st.info(
            f"💡 **Ringkasan & Saran Jam Operasional:**\n\n"
            f"{seg_summary_line}"
            f"* **Pola Jam Operasional ({hr_min:02d}.00–{hr_max:02d}.00 WIB):** Frekuensi pesanan tertinggi tercatat pada pukul "
            f"**{peak_trx_str} WIB** ({max_trx} pesanan/jam), sedangkan puncak **pemasukan (omzet)** terjadi pada pukul "
            f"**{peak_omz_hour:02d}.00 WIB** (**{format_idr(peak_omz_val)}**).\n"
            f"* **Saran untuk Toko:** Pada periode ramai dan akhir pekan (Jumat–Minggu) saat toko fokus merangkai pesanan, fitur "
            f"**Asisten Rekomendasi Bunga di Website** dapat membantu menjawab pertanyaan harga dan pilihan buket pelanggan secara otomatis."
        )

# ------------------------------------------------------------------------------
# TAB 3: ACARA PEMBELI & CARA PEMBAYARAN
# ------------------------------------------------------------------------------
with tab3:
    if total_tx == 0:
        st.info("Belum ada catatan pesanan pada pilihan filter saat ini (Total Pemasukan: Rp0).")
    else:
        c1, c2 = st.columns([1.25, 1])

        with c1:
            ev_df = (
                df_valid.groupby("event_category", as_index=False)
                .agg(omzet=("total_price", "sum"), transaksi=("transaction_id", "count"))
                .sort_values("omzet", ascending=False)
            )
            fig_ev = px.bar(
                ev_df,
                x="event_category",
                y="omzet",
                color="transaksi",
                title="Pemasukan Berdasarkan Acara Pembeli",
                labels={"event_category": "Jenis Acara", "omzet": "Pemasukan (Rp)", "transaksi": "Jumlah Pesanan"},
                color_continuous_scale="Tealgrn",
            )
            st.plotly_chart(fig_ev, use_container_width=True)

        with c2:
            pay_df = (
                df_valid.groupby("payment_method", as_index=False)
                .agg(transaksi=("transaction_id", "count"), omzet=("total_price", "sum"))
            )
            fig_pay = px.pie(
                pay_df,
                names="payment_method",
                values="transaksi",
                hole=0.45,
                title="Cara Pembayaran Favorit Pelanggan",
            )
            st.plotly_chart(fig_pay, use_container_width=True)

        ev_by_trx = ev_df.sort_values("transaksi", ascending=False)
        ev_by_omz = ev_df.sort_values("omzet", ascending=False)
        top_ev_trx_name = ev_by_trx.iloc[0]["event_category"]
        top_ev_trx_cnt = int(ev_by_trx.iloc[0]["transaksi"])
        top_ev_omz_name = ev_by_omz.iloc[0]["event_category"]
        top_ev_omz_val = float(ev_by_omz.iloc[0]["omzet"])
        next_ev_list = ", ".join(ev_by_trx["event_category"].iloc[1:4].tolist())

        pay_sorted = pay_df.sort_values("transaksi", ascending=False)
        top_pay = pay_sorted.iloc[0]["payment_method"]
        top_pay_pct = (pay_sorted.iloc[0]["transaksi"] / total_tx * 100) if total_tx > 0 else 0

        st.info(
            f"💡 **Ringkasan & Saran Pembayaran:**\n\n"
            f"* **Acara Terbanyak & Omzet Tertinggi:** Dari jumlah pesanan, momen terbanyak adalah **{top_ev_trx_name}** "
            f"({top_ev_trx_cnt} pesanan), diikuti oleh **{next_ev_list or '-'}**. Dari nilai pemasukan, penyumbang terbesar adalah "
            f"**{top_ev_omz_name}** (**{format_idr(top_ev_omz_val)}**).\n"
            f"* **Cara Bayar Favorit:** Pembayaran paling sering menggunakan **{top_pay}** ({top_pay_pct:.1f}% pesanan), "
            f"sehingga dukungan pembayaran digital (**QRIS**) di website sudah sesuai dengan kebiasaan pelanggan dan kebijakan toko."
        )

# ------------------------------------------------------------------------------
# TAB 4: DAFTAR HARGA KATALOG & PENILAIAN PEMBELI
# ------------------------------------------------------------------------------
with tab4:
    r1, r2 = st.columns([1.2, 1])

    with r1:
        df_main_prod = df_catalog_base[df_catalog_base["item_type"] == "product"].copy()
        fig_price = px.box(
            df_main_prod,
            x="category",
            y="price",
            points="all",
            color="category",
            title="Rentang Harga Produk per Kategori",
            labels={"category": "Kategori Produk", "price": "Harga Dasar (Rp)"},
        )
        fig_price.update_layout(showlegend=False)
        st.plotly_chart(fig_price, use_container_width=True)

    with r2:
        sent_df = df_reviews_base["sentiment_label"].value_counts().reset_index()
        sent_df.columns = ["Kesan Ulasan", "Jumlah Ulasan"]
        fig_sent = px.pie(
            sent_df,
            names="Kesan Ulasan",
            values="Jumlah Ulasan",
            hole=0.45,
            title="Penilaian Pembeli di Google Maps",
            color="Kesan Ulasan",
            color_discrete_map={"Positif": "#2E7D32", "Netral": "#F9A825", "Negatif": "#C62828"},
        )
        st.plotly_chart(fig_sent, use_container_width=True)

    pos_count = int((df_reviews_base["review_rating"] == 5).sum()) if "review_rating" in df_reviews_base.columns else 0
    pos_pct = (pos_count / len(df_reviews_base) * 100) if len(df_reviews_base) > 0 else 0
    st.info(
        f"💡 **Ringkasan Harga & Kepuasan Pelanggan:**\n\n"
        f"* **Pilihan Harga Lengkap:** Katalog toko memiliki **{len(df_main_prod)} jenis produk utama** dengan harga mulai dari "
        f"**{format_idr(df_main_prod['price'].min())}** (bunga tangkai) hingga **{format_idr(df_main_prod['price'].max())}** "
        f"(karangan papan), sehingga bisa menjangkau pembeli dari berbagai anggaran.\n"
        f"* **Kepuasan Pembeli:** Sebanyak **{pos_pct:.1f}% ({pos_count} dari {len(df_reviews_base)})** ulasan di Google Maps "
        f"memberikan bintang 5 (rata-rata **{avg_rating}/5,0**) karena bunga dinilai segar dan pelayanan cepat. "
        f"Untuk mempertahankan rating ini, pastikan pengemasan (*packing*), kualitas kesegaran bunga (termasuk pendampingan staf baru), "
        f"serta kecepatan konfirmasi status pengiriman selalu terjaga saat pesanan sedang padat."
    )

    with st.expander("Lihat Daftar Lengkap Harga Produk Toko"):
        st.dataframe(
            df_catalog_base[["product_id", "product_name", "category", "item_type", "price", "event_tags"]],
            use_container_width=True,
        )