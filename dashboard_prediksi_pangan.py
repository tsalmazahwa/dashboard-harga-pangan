import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

bulan_nama = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]

# =====================================================
# KONFIGURASI HALAMAN
# =====================================================
st.set_page_config(
    page_title="Dashboard Prediksi Harga Pangan",
    layout="wide"
)

# =====================================================
# STYLE (TAMPILAN PROFESIONAL DINAS)
# =====================================================
st.markdown("""
<style>
.stApp {
    background-color: #ecfdf5;
}

section[data-testid="stSidebar"] {
    background-color: #064e3b;
}

section[data-testid="stSidebar"] * {
    color: #f9fafb !important;
}

h1 { color: #166534; }
h2 { color: #166534; }
h3 { color: #14532d; }

div[data-testid="stInfo"] {
    background-color: #d1fae5;
    border-left: 6px solid #22c55e;
    color: #064e3b;
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>

/* ===== Card Wrapper Aman ===== */
.card {
    background-color: white;
    padding: 1.5rem 1.8rem;
    border-radius: 16px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.08);
    margin-bottom: 1.5rem;
}

/* Judul di dalam card */
.card h3 {
    color: #14532d;
    margin-bottom: 10px;
}

/* Text ringkasan */
.card p, .card li {
    color: #064e3b;
    font-size: 16px;
}

/* Divider halus */
.card-divider {
    height: 1px;
    background-color: #d1fae5;
    margin: 1rem 0;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# LOAD DATA
# =====================================================
@st.cache_data
def load_data():
    df = pd.read_excel("harga_pangan.xlsx")

    # Standarisasi nama kolom
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )

    # Mapping bulan ke angka
    bulan_map = {
        "januari":1, "februari":2, "maret":3, "april":4,
        "mei":5, "juni":6, "juli":7, "agustus":8,
        "september":9, "oktober":10, "november":11, "desember":12
    }
    df["bulan_num"] = df["bulan"].map(bulan_map)

    # Kolom harga bulanan (dari data kamu)
    df["rata_rata_bulanan"] = df["ratarata"]

    # Bersihkan data
    df = df.dropna(subset=[
        "komoditas", "tahun", "bulan_num", "rata_rata_bulanan"
    ])

    return df

df = load_data()
komoditas_list = sorted(df["komoditas"].unique())

# =====================================================
# SIDEBAR (RAMAH IBU-IBU)
# =====================================================
st.sidebar.markdown("""
<h2>Pengaturan Data</h2>
<p style="font-size:14px;">
Gunakan menu ini untuk memilih komoditas pangan
yang ingin dianalisis.
</p>
<ul style="font-size:14px;">
<li>Melihat data historis</li>
<li>Prediksi harga tahun 2025</li>
<li>Estimasi harga tahun 2026</li>
</ul>
<hr>
""", unsafe_allow_html=True)

komoditas_list = sorted(df["komoditas"].unique())

komoditas_pilih = st.sidebar.selectbox(
    "Pilih Komoditas Pangan",
    komoditas_list
)

st.sidebar.info(
    "Tips:\n\n"
    "Pilih komoditas di atas.\n"
    "Grafik dan tabel akan diperbarui otomatis."
)

# =====================================================
# FILTER & SIAPKAN DATA
# =====================================================
data = df[df["komoditas"] == komoditas_pilih].copy()
data = data.sort_values(["tahun", "bulan_num"])

data["time_index"] = (
    (data["tahun"] - data["tahun"].min()) * 12 + data["bulan_num"]
)

X = data[["time_index"]]
y = data["rata_rata_bulanan"]

# =====================================================
# KLASIFIKASI BULAN HARGA TERTINGGI (HISTORIS)
# =====================================================
idx_max_hist = data["rata_rata_bulanan"].idxmax()

bulan_tertinggi_hist = bulan_nama[
    int(data.loc[idx_max_hist, "bulan_num"]) - 1
]
harga_tertinggi_hist = data.loc[idx_max_hist, "rata_rata_bulanan"]
tahun_tertinggi_hist = data.loc[idx_max_hist, "tahun"]

# =====================================================
# MODEL REGRESI LINIER
# =====================================================
model = LinearRegression()
model.fit(X, y)

start_index = data["time_index"].max() + 1

idx_2025 = pd.DataFrame(
    np.arange(start_index, start_index + 12),
    columns=["time_index"]
)
pred_2025 = model.predict(idx_2025)

idx_2026 = pd.DataFrame(
    np.arange(start_index + 12, start_index + 24),
    columns=["time_index"]
)
pred_2026 = model.predict(idx_2026)

df_2025 = pd.DataFrame({
    "Bulan": bulan_nama,
    "Prediksi Harga": pred_2025
})

df_2026 = pd.DataFrame({
    "Bulan": bulan_nama,
    "Prediksi Harga": pred_2026
})

# =====================================================
# PREDIKSI 2025
# =====================================================
start_index = data["time_index"].max() + 1

idx_2025 = pd.DataFrame(
    np.arange(start_index, start_index + 12),
    columns=["time_index"]
)
pred_2025 = model.predict(idx_2025)

df_2025 = pd.DataFrame({
    "Bulan": bulan_nama,
    "Prediksi Harga": pred_2025
})

# =====================================================
# KLASIFIKASI BULAN HARGA TERTINGGI (PREDIKSI 2025)
# =====================================================
idx_max_2025 = df_2025["Prediksi Harga"].idxmax()

bulan_tertinggi_2025 = df_2025.loc[idx_max_2025, "Bulan"]
harga_tertinggi_2025 = df_2025.loc[idx_max_2025, "Prediksi Harga"]

# =====================================================
# PROYEKSI 2026
# =====================================================
idx_2026 = pd.DataFrame(
    np.arange(start_index + 12, start_index + 24),
    columns=["time_index"]
)
pred_2026 = model.predict(idx_2026)


df_2026 = pd.DataFrame({
    "Bulan": bulan_nama,
    "Prediksi Harga": pred_2026
})

# =====================================================
# HEADER DASHBOARD
# =====================================================
st.markdown("""
<h1>Dashboard Prediksi Harga Pangan</h1>
<p style="font-size:18px;color:#374151;">
Analisis tren dan proyeksi harga komoditas pangan tingkat konsumen
</p>
<hr>
""", unsafe_allow_html=True)

st.markdown(
    f"<h2>Komoditas Terpilih: {komoditas_pilih}</h2>",
    unsafe_allow_html=True
)

# =====================================================
# HASIL KLASIFIKASI
# =====================================================
st.subheader("Hasil Klasifikasi Bulan Harga Tertinggi")

colA, colB = st.columns(2)

with colA:
    st.markdown(f"""
    <div class="card">
    <h3>📊 Berdasarkan Data Historis</h3>
    <div class="card-divider"></div>
    <ul>
        <li><b>Bulan harga tertinggi:</b> {bulan_tertinggi_hist}</li>
        <li><b>Tahun:</b> {tahun_tertinggi_hist}</li>
        <li><b>Harga tertinggi:</b> Rp {harga_tertinggi_hist:,.0f}</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

with colB:
    st.markdown(f"""
    <div class="card">
    <h3>📈 Berdasarkan Prediksi Tahun 2025</h3>
    <div class="card-divider"></div>
    <ul>
        <li><b>Perkiraan bulan tertinggi:</b> {bulan_tertinggi_2025}</li>
        <li><b>Estimasi harga:</b> Rp {harga_tertinggi_2025:,.0f}</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

# =====================================================
# GRAFIK
# =====================================================
# ===== GRAFIK =====
fig, ax = plt.subplots(figsize=(11, 5))

ax.plot(
    data["time_index"],
    data["rata_rata_bulanan"],
    marker="o",
    linewidth=2,
    color="#1f2937",
    label="Data Historis"
)

ax.plot(
    idx_2025["time_index"],
    pred_2025,
    linestyle="--",
    marker="o",
    linewidth=2,
    color="#2563eb",
    label="Prediksi 2025"
)

ax.plot(
    idx_2026["time_index"],
    pred_2026,
    linestyle=":",
    marker="o",
    linewidth=2,
    color="#7c3aed",
    label="Estimasi 2026"
)

ax.set_xlabel("Waktu (Index Bulanan)")
ax.set_ylabel("Harga (Rp)")
ax.legend()
ax.grid(True, alpha=0.3)

# ⬇️ BARU SETELAH FIG JADI
with st.container():
    st.subheader("Grafik Pergerakan dan Prediksi Harga")
    st.pyplot(fig)

# =====================================================
# TABEL (SAMPINGAN)
# =====================================================
col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class='card' style='text-align:center;'>
        <h3>Prediksi Harga Tahun 2025</h3>
    """, unsafe_allow_html=True)

    st.dataframe(
        df_2025.style.format({"Prediksi Harga": "Rp {:,.0f}"}),
        use_container_width=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class='card' style='text-align:center;'>
        <h3>Estimasi Harga Tahun 2026</h3>
    """, unsafe_allow_html=True)

    st.dataframe(
        df_2026.style.format({"Prediksi Harga": "Rp {:,.0f}"}),
        use_container_width=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

# =====================================================
# RINGKASAN ANALISIS
# =====================================================
rata_2025 = df_2025["Prediksi Harga"].mean()
rata_2026 = df_2026["Prediksi Harga"].mean()
kenaikan = rata_2026 - rata_2025

st.divider()

st.subheader("Ringkasan Analisis")

st.markdown("""
<div class="card">
<h3>📌 Ringkasan Analisis</h3>
<div class="card-divider"></div>
<ul>
<li><b>Rata-rata harga tahun 2025:</b> Rp {:,.0f}</li>
<li><b>Rata-rata harga tahun 2026:</b> Rp {:,.0f}</li>
<li><b>Perubahan estimasi harga:</b> Rp {:,.0f}</li>
</ul>
</div>
""".format(rata_2025, rata_2026, kenaikan), unsafe_allow_html=True)
# =====================================================
# FOOTER
# =====================================================
st.markdown("""
<hr style="margin-top:40px; margin-bottom:10px;">
<p style="
    text-align:center;
    font-size:13px;
    color:#065f46;
">
Created by <b>Magang UNESA 2025</b> – DAFSA
</p>
""", unsafe_allow_html=True)
