"""
Books to Scrape analytics project

This script crawls the Books to Scrape website and saves the complete dataset
as books_data.csv.
"""

import re
import time
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
OUTPUT_CSV = Path(__file__).parent / "books_data.csv"
SESSION = requests.Session()

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def get_soup(url: str) -> BeautifulSoup:
    response = SESSION.get(url, timeout=20)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def extract_category(soup: BeautifulSoup) -> str:
    category_tag = soup.select_one("ul.breadcrumb li:nth-last-child(2) a")
    return category_tag.text.strip() if category_tag else "Unknown"


def get_book_category(product_url: str) -> str:
    try:
        product_soup = get_soup(product_url)
        return extract_category(product_soup)
    except Exception:
        return "Unknown"


def parse_book(article, page_url: str) -> dict:
    title = article.h3.a["title"].strip()
    relative_url = article.h3.a["href"]
    product_link = urljoin(page_url, relative_url)

    price_text = article.select_one(".price_color").text.strip()
    price_value = re.search(r"[0-9]+\.[0-9]+", price_text)
    price = float(price_value.group(0)) if price_value else 0.0

    rating_class = article.select_one(".star-rating")["class"]
    rating_text = next((cls for cls in rating_class if cls != "star-rating"), "Zero")
    rating = RATING_MAP.get(rating_text, 0)

    availability = article.select_one(".availability").text.strip()
    category = get_book_category(product_link)

    return {
        "title": title,
        "price": price,
        "rating": rating,
        "rating_text": rating_text,
        "availability": availability,
        "category": category,
        "product_page": product_link,
    }


def get_next_page(soup: BeautifulSoup, current_url: str) -> str | None:
    next_button = soup.select_one("li.next > a")
    if not next_button:
        return None
    next_href = next_button["href"]
    return urljoin(current_url, next_href)


def scrape_books() -> pd.DataFrame:
    books = []
    current_url = BASE_URL

    while current_url:
        print(f"Scraping page: {current_url}")
        soup = get_soup(current_url)
        page_books = soup.select("article.product_pod")
        for book in page_books:
            books.append(parse_book(book, current_url))
            time.sleep(0.05)
        next_url = get_next_page(soup, current_url)
        current_url = next_url
        time.sleep(0.5)

    df = pd.DataFrame(books)
    return clean_data(df)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0).astype(int)
    df["title"] = df["title"].fillna("Unknown title").astype(str)
    df["availability"] = df["availability"].fillna("Unknown").astype(str)
    df["category"] = df.get("category", "Unknown").fillna("Unknown").astype(str)
    df = df.dropna(subset=["title", "price", "rating"])
    return df


def save_data(df: pd.DataFrame, path: Path = OUTPUT_CSV) -> None:
    df.to_csv(path, index=False, encoding="utf-8")
    print(f"Saved {len(df)} books to {path}")


def main() -> None:
    df = scrape_books()
    save_data(df)

    print("Data sample:")
    print(df.head())


if __name__ == "__main__":
    main()
