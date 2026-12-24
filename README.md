# Module 04 — Python Data & APIs

An end-to-end **Data Analysis & REST API Integration Application** built for **Codomax Digital Internship — Module 04 (Python Data & APIs)**.

## What It Does

1. **Loads** a messy retail sales dataset (`data/sample_sales_raw.csv`) into a Pandas DataFrame.
2. **Cleans & Transforms** data: normalizes text casing, removes duplicates, drops invalid dates and non-positive numeric rows, imputes missing ratings (category median) and discounts (`0%`), and computes vectorized revenue features with NumPy.
3. **Analyzes** KPIs (total revenue, AOV, median, std dev, 90th percentile), category/region/monthly breakdowns, top products, and a Region × Category pivot table.
4. **Consumes a Live REST API** (`open.er-api.com`) using `requests` to convert INR revenue into USD, EUR, GBP, JPY, and SGD (with automatic offline fallback).
5. **Visualizes & Reports** results as 4 high-resolution Matplotlib PNG charts plus automated **HTML**, **Markdown**, and **JSON** reports in `outputs/`.

## Project Structure

```text
codomax-module04-data-and-apis/
├── data/
│   └── sample_sales_raw.csv              # Intentionally messy sample sales dataset
├── notebooks/
│   └── module04_data_and_apis.ipynb      # Google Colab–ready notebook
├── src/
│   ├── analyzer.py                       # NumPy & Pandas cleaning + KPIs
│   ├── api_client.py                     # REST API client with graceful fallback
│   ├── visualizer.py                     # Matplotlib chart generator (4 charts)
│   └── report_generator.py               # HTML, Markdown & JSON report builder
├── tests/
│   └── test_analysis.py                  # Automated pytest suite
├── main.py                               # Pipeline entry point
├── requirements.txt
├── LINKEDIN_POST.md
└── README.md
```

## Quick Start

```bash
pip install -r requirements.txt

# Run complete pipeline (live REST API + charts + HTML/MD reports)
python main.py

# Run offline without internet access
python main.py --offline

# Run tests
pytest -v
```

## Google Colab Notebook

Open `notebooks/module04_data_and_apis.ipynb` directly in Google Colab:
- Open directly in Google Colab:
  https://colab.research.google.com/github/xokiwi/codomax-module04-data-and-apis/blob/main/notebooks/module04_data_and_apis.ipynb

## Author

**Sarugesh P** (BE.CSE) — Codomax Digital Python Internship
