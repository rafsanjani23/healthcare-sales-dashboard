import streamlit as st
import pandas as pd
import plotly.express as px

# ---------- Load data ----------
@st.cache_data
def load_data(path="data/healthcare_sales.csv"):
    df = pd.read_csv(path, parse_dates=["Date"])
    return df

# Sesuaikan path jika file ada di lokasi lain
df = load_data("data/healthcare_sales.csv")

# ---------- Sidebar ----------
st.sidebar.title("⚙️ Filter Data")
st.sidebar.markdown("Sesuaikan filter di bawah untuk eksplorasi data penjualan.")

# Styling sidebar dengan markdown (CSS injection)
st.sidebar.markdown(
    """
    <style>
        .sidebar .sidebar-content {
            background-color: #f9f9f9;
            padding: 10px;
            border-radius: 12px;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Filter tanggal (date range)
min_date = df["Date"].min()
max_date = df["Date"].max()
date_range = st.sidebar.date_input(
    "📅 Pilih Rentang Tanggal",
    [min_date, max_date],
    min_value=min_date,
    max_value=max_date
)

# Filter Produk
with st.sidebar.expander("🛒 Pilih Produk", expanded=True):
    selected_products = st.multiselect(
        "Produk",
        options=df['Product'].unique(),
        default=df['Product'].unique()
    )

# Filter Daerah
with st.sidebar.expander("📍 Pilih Daerah", expanded=False):
    selected_regions = st.multiselect(
        "Daerah",
        options=df['Region'].unique(),
        default=df['Region'].unique()
    )

# Filter Segment
with st.sidebar.expander("🧑‍⚕️ Pilih Segment", expanded=False):
    selected_segments = st.multiselect(
        "Segment",
        options=df['Segment'].unique(),
        default=df['Segment'].unique()
    )

# Footer
st.sidebar.markdown("---")
st.sidebar.info("📊 Retail Sales Dashboard - by Rafsanjani")

# ---------- Apply filters ----------
filtered = df[
    (df['Product'].isin(selected_products)) &
    (df['Region'].isin(selected_regions)) &
    (df['Segment'].isin(selected_segments)) &
    (df['Date'].between(pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])))
].copy()

# ---------- Judul & KPI ----------
st.title("📊 Retail Sales Dashboard - Alat Kesehatan")
st.markdown("Dataset: toko online alat kesehatan (mahasiswa kedokteran & tenaga medis)")

total_sales = int(filtered['Sales'].sum())
total_orders = filtered['OrderID'].nunique()
total_qty = int(filtered['Quantity'].sum())

col1, col2, col3 = st.columns(3)
col1.metric("Total Sales (Rp)", f"{total_sales:,}")
col2.metric("Total Orders", f"{total_orders}")
col3.metric("Total Quantity", f"{total_qty}")

# ---------- Sales trend (per bulan) ----------
st.subheader("Sales Trend per Bulan")
ts = filtered.groupby(pd.Grouper(key='Date', freq='M')).sum(numeric_only=True).reset_index()
if not ts.empty:
    ts['Month'] = ts['Date'].dt.strftime("%Y-%m")
    fig_ts = px.line(ts, x='Month', y='Sales', markers=True, title="Sales per Bulan")
    st.plotly_chart(fig_ts, use_container_width=True)
else:
    st.info("Tidak ada data pada rentang tanggal / filter terpilih.")

# ---------- Top products ----------
st.subheader("Top Produk berdasarkan Sales")
top_prod = filtered.groupby('Product')['Sales'].sum().reset_index().sort_values('Sales', ascending=False)
if not top_prod.empty:
    fig_top = px.bar(top_prod, x='Product', y='Sales', title="Top Produk")
    st.plotly_chart(fig_top, use_container_width=True)

# ---------- Category share ----------
st.subheader("Sales by Category")
cat_share = filtered.groupby('Category')['Sales'].sum().reset_index()
if not cat_share.empty:
    fig_cat = px.pie(cat_share, names='Category', values='Sales', title="Share Sales per Kategori")
    st.plotly_chart(fig_cat, use_container_width=True)

# ---------- Table & download ----------
st.subheader("Tabel Data (hasil filter)")
st.dataframe(filtered)

csv = filtered.to_csv(index=False).encode('utf-8')
st.download_button("Download CSV hasil filter", data=csv, file_name="filtered_healthcare_sales.csv", mime="text/csv")

# ---------- Insight Otomatis ----------
st.subheader("📌 Insight Otomatis")
if not filtered.empty:
    # Produk dengan sales tertinggi
    best_product = filtered.groupby("Product")["Sales"].sum().idxmax()
    best_sales = filtered.groupby("Product")["Sales"].sum().max()

    # Daerah terbaik
    best_region = filtered.groupby("Region")["Sales"].sum().idxmax()

    # Perbandingan bulan terakhir
    sales_per_month = filtered.groupby(pd.Grouper(key="Date", freq="M"))["Sales"].sum()
    if len(sales_per_month) >= 2:
        growth = (sales_per_month.iloc[-1] - sales_per_month.iloc[-2]) / sales_per_month.iloc[-2] * 100
    else:
        growth = 0

    st.write(f"✅ Produk paling laku: **{best_product}** dengan total penjualan Rp {best_sales:,.0f}")
    st.write(f"✅ Region terbaik: **{best_region}** dengan penjualan tertinggi")
    st.write(f"📈 Pertumbuhan bulan terakhir: **{growth:.2f}%** dibanding bulan sebelumnya")
else:
    st.info("Tidak ada data untuk dianalisis.")
