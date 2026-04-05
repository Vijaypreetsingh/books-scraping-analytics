# Books Scraping Analytics

A Python project that scrapes book data from [Books to Scrape](https://books.toscrape.com), stores the results in CSV, and provides an interactive Streamlit analytics dashboard.

## Project structure

```
books-scraping-analytics
│
├── scraper.py
├── books_data.csv
├── dashboard.py
├── requirements.txt
└── README.md
```

## Features

- Scrapes every book page automatically
- Extracts title, price, rating, availability, category, and product URL
- Converts text ratings into numeric values
- Saves cleaned data to `books_data.csv`
- Automatically refreshes the dataset when the dashboard runs if the CSV is missing or stale
- Interactive dashboard with KPI cards, category filters, and Plotly charts for top-rated and category price analysis

## Setup

1. Create a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

1. Run the scraper:

```bash
python scraper.py
```

2. Launch the dashboard:

```bash
streamlit run dashboard.py
```

## Dashboard filters

- Rating
- Price range

## Notes

This example uses `requests`, `BeautifulSoup`, `pandas`, `streamlit`, and `plotly` to provide a complete analytics workflow.
