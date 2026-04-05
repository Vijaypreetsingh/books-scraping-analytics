"""
Streamlit dashboard for Books to Scrape analytics.
Run with: streamlit run dashboard.py
"""

import time
from pathlib import Path

from scraper import save_data, scrape_books
import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).parent / "books_data.csv"
MAX_DATA_AGE_HOURS = 24


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0).astype(int)
    if "category" not in df.columns:
        df["category"] = pd.Series(["Unknown"] * len(df), index=df.index)
    else:
        df["category"] = df["category"].fillna("Unknown").astype(str)
    return df


def is_data_stale(path: Path, max_age_hours: int = MAX_DATA_AGE_HOURS) -> bool:
    if not path.exists():
        return True
    age_seconds = time.time() - path.stat().st_mtime
    return age_seconds > max_age_hours * 3600


def ensure_data(path: Path, force_refresh: bool = False) -> pd.DataFrame:
    if not path.exists() or is_data_stale(path) or force_refresh:
        with st.spinner("Scraping latest book data... This may take a minute."):
            df = scrape_books()
            save_data(df, path)
    return load_data(path)


def build_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")
    ratings = sorted(df["rating"].unique())
    categories = sorted(df["category"].unique())

    selected_ratings = st.sidebar.multiselect("Rating", options=ratings, default=ratings)
    selected_categories = st.sidebar.multiselect("Category", options=categories, default=categories)

    min_price = float(df["price"].min())
    max_price = float(df["price"].max())
    price_range = st.sidebar.slider("Price range", min_value=min_price, max_value=max_price, value=(min_price, max_price))

    filtered = df[
        (df["rating"].isin(selected_ratings))
        & (df["category"].isin(selected_categories))
        & (df["price"] >= price_range[0])
        & (df["price"] <= price_range[1])
    ]
    return filtered


def display_kpis(df: pd.DataFrame) -> None:
    total_books = len(df)
    unique_categories = df["category"].nunique()
    average_price = df["price"].mean()
    highest_price = df["price"].max()
    lowest_price = df["price"].min()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total books", total_books)
    col2.metric("Categories", unique_categories)
    col3.metric("Average price", f"£{average_price:.2f}")
    col4.metric("Highest price", f"£{highest_price:.2f}")
    col5.metric("Lowest price", f"£{lowest_price:.2f}")


def display_charts(df: pd.DataFrame) -> None:
    st.subheader("Price distribution")
    fig_price = px.histogram(df, x="price", nbins=20, title="Price Distribution", labels={"price": "Price (£)"})
    st.plotly_chart(fig_price, use_container_width=True)

    st.subheader("Top 10 most expensive books")
    top_books = df.nlargest(10, "price")[["title", "price"]]
    fig_top = px.bar(
        top_books[::-1],
        x="price",
        y="title",
        orientation="h",
        title="Top 10 Most Expensive Books",
        labels={"title": "Book", "price": "Price (£)"},
    )
    st.plotly_chart(fig_top, use_container_width=True)

    st.subheader("Top-rated books")
    top_rated = df.sort_values(["rating", "price"], ascending=[False, False]).head(10)
    fig_top_rated = px.bar(
        top_rated[::-1],
        x="rating",
        y="title",
        color="price",
        orientation="h",
        title="Top Rated Books",
        labels={"title": "Book", "rating": "Rating", "price": "Price (£)"},
        color_continuous_scale="Viridis",
    )
    st.plotly_chart(fig_top_rated, use_container_width=True)

    st.subheader("Price comparison by category")
    category_prices = (
        df.groupby("category", as_index=False)["price"]
        .mean()
        .sort_values("price", ascending=False)
        .head(15)
    )
    fig_category_price = px.bar(
        category_prices[::-1],
        x="price",
        y="category",
        orientation="h",
        title="Average Price by Category",
        labels={"category": "Category", "price": "Average Price (£)"},
    )
    st.plotly_chart(fig_category_price, use_container_width=True)

    st.subheader("Rating distribution")
    rating_counts = df["rating"].value_counts().sort_index().reset_index(name="count")
    rating_counts.columns = ["rating", "count"]
    fig_rating = px.bar(
        rating_counts,
        x="rating",
        y="count",
        title="Rating Distribution",
        labels={"rating": "Rating", "count": "Count"},
    )
    st.plotly_chart(fig_rating, use_container_width=True)

    st.subheader("Availability analysis")
    availability_df = df["availability"].value_counts().reset_index()
    availability_df.columns = ["Availability", "Count"]
    fig_availability = px.pie(
        availability_df,
        names="Availability",
        values="Count",
        title="Book Availability",
    )
    st.plotly_chart(fig_availability, use_container_width=True)


def main() -> None:
    st.set_page_config(page_title="Books Scraping Analytics", layout="wide")
    st.title("Books to Scrape — Analytics Dashboard")
    st.write("Explore book pricing, category performance, and rating trends across the dataset.")

    force_refresh = st.sidebar.button("Refresh dataset")
    df = ensure_data(DATA_PATH, force_refresh=force_refresh)
    filtered_df = build_sidebar_filters(df)

    display_kpis(filtered_df)
    display_charts(filtered_df)

    with st.expander("Show raw data"):
        st.dataframe(filtered_df)


if __name__ == "__main__":
    main()
