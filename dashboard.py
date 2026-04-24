import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="E-Commerce Sales Dashboard",
    page_icon="📊",
    layout="wide"
)
sns.set_style("whitegrid")

# LOAD DATA
# =====================================================
df = pd.read_csv("main_data.csv")

# datetime
df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"])

# TITLE
# =====================================================
st.title("📊 E-Commerce Business Dashboard")
st.markdown(
"""
  
Dashboard ini dirancang untuk menyajikan hasil analisis data **transaksi e-commerce** secara visual dan interaktif, sehingga memudahkan pengguna dalam memahami kondisi bisnis secara menyeluruh. Fokus utama analisis mencakup tren penjualan, performa operasional, dan persebaran pelanggan di berbagai wilayah.

Melalui dashboard ini, stakeholder dapat memantau perkembangan jumlah pesanan dan pendapatan dari waktu ke waktu, mengevaluasi efektivitas proses operasional berdasarkan status pesanan, serta mengidentifikasi wilayah dengan kontribusi pelanggan terbesar. Informasi tersebut dapat digunakan sebagai dasar dalam pengambilan keputusan bisnis, penyusunan strategi pemasaran, serta perencanaan pengembangan usaha secara lebih tepat sasaran.

"""
)

st.markdown("---")

# SIDEBAR
# =====================================================
st.sidebar.header("🔍 Filter Dashboard")

selected_state = st.sidebar.multiselect(
    "Pilih Customer State",
    options=sorted(df["customer_state"].dropna().unique()),
    default=sorted(df["customer_state"].dropna().unique())
)

filtered_df = df[df["customer_state"].isin(selected_state)]

# KPI
# =====================================================
total_revenue = filtered_df["payment_value"].sum()
total_orders = filtered_df["order_id"].nunique()
total_customer = filtered_df["customer_unique_id"].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("💰 Total Revenue", f"{total_revenue:,.0f}")
col2.metric("📦 Total Orders", f"{total_orders:,}")
col3.metric("👤 Total Customers", f"{total_customer:,}")

st.markdown("---")

# SECTION 1
# =====================================================
st.header("1. Tren Order dan Revenue dari Waktu ke Waktu (selama 24 bulan)")

filtered_df["year_month"] = filtered_df["order_purchase_timestamp"].dt.to_period("M").astype(str)

monthly_df = filtered_df.groupby("year_month").agg(
    total_orders=("order_id", "nunique"),
    total_revenue=("payment_value", "sum")
).reset_index()

fig, ax1 = plt.subplots(figsize=(15,6))

sns.lineplot(
    data=monthly_df,
    x="year_month",
    y="total_orders",
    marker="o",
    color="#1f77b4",
    linewidth=2.5,
    ax=ax1
)

ax1.set_ylabel("Total Orders", color="#1f77b4")
ax1.tick_params(axis='y', labelcolor="#1f77b4")
ax1.tick_params(axis='x', rotation=45)

ax2 = ax1.twinx()

sns.lineplot(
    data=monthly_df,
    x="year_month",
    y="total_revenue",
    marker="o",
    color="#2ca02c",
    linewidth=2.5,
    ax=ax2
)

ax2.set_ylabel("Revenue", color="#2ca02c")
ax2.tick_params(axis='y', labelcolor="#2ca02c")

plt.title("Monthly Orders and Revenue", fontsize=16, weight="bold")

st.pyplot(fig)

st.info("""
📌 **Penjelasan Visualisasi**

Grafik menunjukkan hubungan antara jumlah pesanan dan pendapatan setiap bulan.

- Garis biru menunjukkan **jumlah order**.
- Garis hijau menunjukkan **revenue**.

 Insight Tren Order & Revenue
Jumlah pesanan dan pendapatan menunjukkan tren pertumbuhan positif sejak awal periode pengamatan pada tahun 2016 hingga mencapai performa terbaik pada periode 2017–2018.
Puncak performa terjadi pada November 2017, menjadikannya bulan dengan kinerja tertinggi selama periode analisis.
Memasuki tahun 2018, performa bisnis tetap stabil, dengan jumlah pesanan yang konsisten berada pada kisaran 6.000–7.000 transaksi per bulan hingga pertengahan tahun.
Pergerakan jumlah order dan revenue terlihat searah, yang menunjukkan bahwa peningkatan pendapatan terutama didorong oleh bertambahnya volume transaksi, bukan semata-mata kenaikan nilai transaksi per pesanan.
Penurunan signifikan pada September–Oktober 2018 kemungkinan disebabkan oleh data yang belum lengkap pada akhir periode pengamatan, sehingga perlu diperhatikan dalam interpretasi hasil analisis.
""")

st.markdown("---")

# SECTION 2
# =====================================================
st.header("2. Distribusi Status Pesanan")

status_df = filtered_df["order_status"].value_counts().reset_index()
status_df.columns = ["order_status", "total"]

# Hitung Persentase Non Delivered
total_orders = status_df["total"].sum()
delivered_orders = status_df[status_df["order_status"] == "delivered"]["total"].values[0]
non_delivered = total_orders - delivered_orders
percentage_non = (non_delivered / total_orders) * 100

fig, ax = plt.subplots(figsize=(12,5))

bars = sns.barplot(
    data=status_df,
    x="order_status",
    y="total",
    palette="viridis"
)

# Tambahkan angka di atas batang
for p in bars.patches:
    bars.annotate(f'{int(p.get_height()):,}',
                  (p.get_x() + p.get_width()/2., p.get_height()),
                  ha='center', va='bottom', fontsize=9)

plt.title("Order Status Distribution", fontsize=16, weight="bold")
plt.xlabel("Order Status")
plt.ylabel("Jumlah Order")
plt.xticks(rotation=25)

st.pyplot(fig)

# Metric Persentase
st.metric(
    label="Persentase Pesanan Tidak Delivered",
    value=f"{percentage_non:.2f}%"
)

st.info(f"""
📌 **Penjelasan Visualisasi**

- Status **delivered** mendominasi total transaksi.
- Persentase pesanan yang **tidak mencapai delivered** sebesar **{percentage_non:.2f}%**.
- Status canceled dan unavailable tergolong rendah.
- Hal ini menunjukkan sistem operasional dan pengiriman berjalan cukup baik.
""")

st.markdown("---")

# SECTION 3
# =====================================================
st.header("3. Persebaran Customer Berdasarkan State")

state_df = filtered_df["customer_state"].value_counts().head(10).reset_index()
state_df.columns = ["customer_state", "total_customer"]

fig, ax = plt.subplots(figsize=(12,5))

sns.barplot(
    data=state_df,
    x="customer_state",
    y="total_customer",
    palette="magma"
)

plt.title("Top 10 Customer by State", fontsize=16, weight="bold")
plt.xlabel("State")
plt.ylabel("Jumlah Customer")

st.pyplot(fig)

st.info("""
📌 **Penjelasan Visualisasi**

Grafik menampilkan 10 state dengan jumlah pelanggan terbanyak.

- **SP (São Paulo)** menjadi wilayah dengan customer tertinggi.

Insight Persebaran Customer Berdasarkan State
Grafik menampilkan 10 state dengan jumlah pelanggan terbanyak. SP (São Paulo) menjadi wilayah dengan jumlah customer tertinggi, disusul oleh RJ dan MG.
Dominasi SP, RJ, dan MG menunjukkan bahwa sebagian besar pelanggan berasal dari wilayah tenggara Brazil, yang dikenal sebagai pusat ekonomi dan kawasan dengan aktivitas perdagangan tinggi. Hal ini menandakan perusahaan memiliki basis pelanggan yang kuat di wilayah dengan potensi pasar besar.
Di sisi lain, jumlah pelanggan pada state di luar tiga besar terlihat jauh lebih rendah. Kondisi ini membuka peluang bagi perusahaan untuk melakukan ekspansi pemasaran, promosi, atau strategi akuisisi pelanggan baru di wilayah dengan penetrasi pasar yang masih rendah.
""")

st.markdown("---")

# SECTION 4
# =====================================================
st.header("4. Metode Pembayaran yang Digunakan")

payment_df = filtered_df["payment_type"].value_counts().reset_index()
payment_df.columns = ["payment_type", "total"]

fig, ax = plt.subplots(figsize=(10,5))

sns.barplot(
    data=payment_df,
    x="payment_type",
    y="total",
    palette="Set2"
)

plt.title("Payment Type Distribution", fontsize=16, weight="bold")
plt.xlabel("Payment Type")
plt.ylabel("Jumlah Transaksi")

st.pyplot(fig)

st.info("""
📌 **Penjelasan Visualisasi**

Grafik menunjukkan metode pembayaran yang paling sering digunakan pelanggan.

Insight Metode Pembayaran Pelanggan
Grafik menunjukkan distribusi metode pembayaran yang paling sering digunakan pelanggan dalam melakukan transaksi. Credit card menjadi metode pembayaran yang paling dominan, menandakan bahwa pelanggan cenderung memilih cara pembayaran yang praktis, fleksibel, serta memungkinkan cicilan.
Metode pembayaran boleto menempati posisi kedua, yang menunjukkan bahwa sebagian pelanggan masih memilih opsi pembayaran tunai melalui sistem pembayaran tradisional yang umum digunakan di Brazil.
Sementara itu, voucher dan debit card memiliki proporsi penggunaan yang lebih kecil dibandingkan dua metode utama lainnya, sehingga kontribusinya terhadap total transaksi relatif rendah.
Secara keseluruhan, pola ini menunjukkan bahwa pelanggan lebih nyaman menggunakan metode pembayaran modern dan fleksibel, khususnya kartu kredit, dalam bertransaksi di platform e-commerce.
""")

st.markdown("---")

# SECTION 5
# =====================================================
st.header("5. RFM Analysis (Customer Behavior)")

# reference date
snapshot_date = filtered_df["order_purchase_timestamp"].max() + pd.Timedelta(days=1)

# create RFM table
rfm_df = filtered_df.groupby("customer_unique_id").agg({
    "order_purchase_timestamp": lambda x: (snapshot_date - x.max()).days,
    "order_id": "nunique",
    "payment_value": "sum"
}).reset_index()

rfm_df.columns = ["customer_unique_id", "Recency", "Frequency", "Monetary"]

# KPI RFM
col1, col2, col3 = st.columns(3)

col1.metric("Avg Recency (days)", f"{rfm_df['Recency'].mean():.0f}")
col2.metric("Avg Frequency", f"{rfm_df['Frequency'].mean():.2f}")
col3.metric("Avg Monetary", f"{rfm_df['Monetary'].mean():,.0f}")

st.markdown("### Top 10 Customer by Spending")

top_customer = rfm_df.sort_values(by="Monetary", ascending=False).head(10)

fig, ax = plt.subplots(figsize=(12,5))

sns.barplot(
    data=top_customer,
    x="Monetary",
    y="customer_unique_id",
    palette="Blues_r"
)

plt.title("Top 10 Customers by Monetary Value", fontsize=16, weight="bold")
plt.xlabel("Total Spending")
plt.ylabel("Customer ID")

st.pyplot(fig)

# Frequency Distribution
st.markdown("### Distribusi Frekuensi Pembelian")

freq_df = rfm_df["Frequency"].value_counts().sort_index().reset_index()
freq_df.columns = ["Frequency", "Total Customer"]

fig, ax = plt.subplots(figsize=(10,5))

sns.barplot(
    data=freq_df.head(10),
    x="Frequency",
    y="Total Customer",
    palette="Greens"
)

plt.title("Purchase Frequency Distribution", fontsize=16, weight="bold")
plt.xlabel("Jumlah Pembelian")
plt.ylabel("Jumlah Customer")

st.pyplot(fig)

# Insight
st.info("""
📌 **Penjelasan Visualisasi**

RFM Analysis digunakan untuk memahami perilaku pelanggan berdasarkan tiga indikator utama:

- **Recency**: Seberapa baru pelanggan melakukan pembelian.
- **Frequency**: Seberapa sering pelanggan bertransaksi.
- **Monetary**: Total nilai belanja pelanggan.

### Insight RFM

- Sebagian besar pelanggan memiliki **Frequency = 1**, yang berarti mayoritas customer hanya melakukan satu kali transaksi.
- Customer dengan nilai **Monetary tertinggi** merupakan pelanggan paling bernilai dan berpotensi menjadi prioritas dalam strategi retensi.
- Nilai rata-rata **Recency** membantu mengukur seberapa aktif pelanggan saat ini.
- Pelanggan dengan Recency rendah, Frequency tinggi, dan Monetary tinggi merupakan kategori **loyal customer**.

### Rekomendasi Bisnis

- Berikan promo repeat order kepada pelanggan dengan Frequency rendah.
- Lakukan loyalty program untuk pelanggan dengan Monetary tinggi.
- Re-engagement campaign untuk pelanggan dengan Recency tinggi (sudah lama tidak belanja).
""")

st.markdown("---")

# SECTION 6
# =====================================================
st.header("6. Geospatial Analysis Customer Distribution")

geo_df = filtered_df["customer_state"].value_counts().reset_index()
geo_df.columns = ["state", "total_customer"]

st.bar_chart(
    geo_df.set_index("state")
)

st.info("""
📌 **Penjelasan Visualisasi Geospatial**

- Pelanggan terkonsentrasi di wilayah **SP, RJ, dan MG**.
- State SP menjadi pusat pelanggan terbesar.
- Wilayah tenggara Brazil mendominasi pasar.
""")

# FINAL CONCLUSION
# =====================================================
st.header("📌 Kesimpulan Utama")

st.success("""
1. Bisnis menunjukkan pertumbuhan positif dari sisi order maupun revenue. Jumlah pesanan dan pendapatan mengalami peningkatan sepanjang periode pengamatan, dengan puncak performa terjadi pada November 2017 yang mencatat jumlah order dan revenue tertinggi. Memasuki tahun 2018, performa bisnis tetap stabil pada level tinggi, menandakan pertumbuhan yang berkelanjutan serta meningkatnya kepercayaan pelanggan.
2. Mayoritas pesanan berhasil selesai dengan status delivered, menandakan operasional berjalan baik. Dominasi status delivered menunjukkan bahwa proses pemenuhan pesanan dan pengiriman berjalan efektif. Sementara itu, jumlah pesanan berstatus canceled dan unavailable relatif kecil dibanding total transaksi, sehingga tingkat gangguan operasional dapat dikatakan rendah.
3.Customer terkonsentrasi di wilayah SP, RJ, dan MG sebagai pasar utama perusahaan. Sebagian besar pelanggan berasal dari SP (São Paulo), diikuti oleh RJ dan MG. Hal ini menunjukkan bahwa wilayah tenggara Brazil merupakan pusat pasar utama perusahaan dengan potensi transaksi yang tinggi.
4. Credit card menjadi metode pembayaran favorit pelanggan. Sebagian besar transaksi dilakukan menggunakan kartu kredit, diikuti oleh metode boleto. Pola ini menunjukkan bahwa pelanggan lebih menyukai metode pembayaran yang praktis, fleksibel, dan mendukung cicilan.
5. Perusahaan memiliki peluang ekspansi pasar di wilayah selain top state utama. Dominasi pelanggan pada beberapa state utama menunjukkan masih adanya ruang pertumbuhan di wilayah lain dengan jumlah pelanggan lebih rendah. Kondisi ini dapat dimanfaatkan melalui strategi promosi dan pemasaran untuk memperluas jangkauan pasar di masa depan.
""")

st.markdown("---")
st.caption("Created with Streamlit • Data Analysis Project • Dwi Aura Ningrum")