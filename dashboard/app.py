import pandas as pd
import psycopg2
import streamlit as st


DB_CONFIG = {
    "host": "localhost",
    "port": 5434,
    "dbname": "ecommerce",
    "user": "jyothish",
    "password": "jyothish",
}


st.set_page_config(page_title="E-commerce Data Dashboard", layout="wide")
st.title("E-commerce Data Dashboard")


@st.cache_data(ttl=60)
def load_products_data() -> pd.DataFrame:
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        query = "SELECT * FROM products;"
        df = pd.read_sql_query(query, conn)
    finally:
        conn.close()

    return df


def _safe_avg(series: pd.Series) -> float:
    numeric = pd.to_numeric(series, errors="coerce")
    if numeric.dropna().empty:
        return 0.0
    return float(numeric.mean())


def _render_price_distribution(df: pd.DataFrame) -> None:
    st.subheader("Price Distribution")
    if "price" not in df.columns or df.empty:
        st.info("Price data is not available.")
        return

    prices = pd.to_numeric(df["price"], errors="coerce").dropna()
    if prices.empty:
        st.info("Price data is not available.")
        return

    bins = pd.cut(prices, bins=8)
    price_dist = bins.value_counts().sort_index()
    price_dist.index = price_dist.index.astype(str)
    st.bar_chart(price_dist)


def _render_rating_distribution(df: pd.DataFrame) -> None:
    st.subheader("Rating Distribution")
    if "rating_rate" not in df.columns or df.empty:
        st.info("Rating column (`rating_rate`) is not present in the `products` table.")
        return

    ratings = pd.to_numeric(df["rating_rate"], errors="coerce").dropna()
    if ratings.empty:
        st.info("No rating values available yet.")
        return

    bins = pd.cut(ratings, bins=[0, 1, 2, 3, 4, 5], include_lowest=True)
    rating_dist = bins.value_counts().sort_index()
    rating_dist.index = rating_dist.index.astype(str)
    st.bar_chart(rating_dist)


try:
    products_df = load_products_data()
except Exception as exc:
    st.error(f"Database connection failed: {exc}")
    st.stop()

if products_df.empty:
    st.warning("Run Airflow DAG first")
    st.stop()

st.subheader("Filters")
category_options = ["All"]
if "category" in products_df.columns:
    categories = sorted(products_df["category"].dropna().astype(str).unique().tolist())
    category_options.extend(categories)

selected_category = st.selectbox("Select category", category_options)

filtered_df = products_df.copy()
if selected_category != "All" and "category" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["category"].astype(str) == selected_category]

st.subheader("Key Metrics")
col1, col2, col3 = st.columns(3)

total_products = int(len(filtered_df))
avg_price = _safe_avg(filtered_df["price"]) if "price" in filtered_df.columns else 0.0
avg_rating = _safe_avg(filtered_df["rating_rate"]) if "rating_rate" in filtered_df.columns else 0.0

col1.metric("Total Products", f"{total_products}")
col2.metric("Average Price", f"${avg_price:,.2f}")
if "rating_rate" in filtered_df.columns:
    col3.metric("Average Rating", f"{avg_rating:.2f}")
else:
    col3.metric("Average Rating", "N/A")

st.subheader("Products Table")
st.dataframe(filtered_df, use_container_width=True)

chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    _render_price_distribution(filtered_df)
with chart_col2:
    _render_rating_distribution(filtered_df)

