"""Data loading, cleaning, transformation, and statistical analysis using NumPy & Pandas."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


@dataclass
class CleaningStats:
    """Tracks data quality improvements applied during preprocessing."""

    raw_rows: int
    duplicates_removed: int
    invalid_dates_removed: int
    invalid_numeric_removed: int
    missing_ratings_imputed: int
    missing_discounts_imputed: int
    cleaned_rows: int

    def to_dict(self) -> dict[str, int]:
        return {
            "raw_rows": self.raw_rows,
            "duplicates_removed": self.duplicates_removed,
            "invalid_dates_removed": self.invalid_dates_removed,
            "invalid_numeric_removed": self.invalid_numeric_removed,
            "missing_ratings_imputed": self.missing_ratings_imputed,
            "missing_discounts_imputed": self.missing_discounts_imputed,
            "cleaned_rows": self.cleaned_rows,
        }


def load_dataset(csv_path: str | Path) -> pd.DataFrame:
    """Load raw CSV sales dataset into a Pandas DataFrame."""
    return pd.read_csv(csv_path)


def clean_sales_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningStats]:
    """Standardize, deduplicate, validate, impute missing values, and derive revenue columns."""
    df = raw_df.copy()
    raw_rows = len(df)

    # Normalize string columns while preserving acronyms like UPI / USB-C
    df["region"] = df["region"].astype(str).str.strip().str.title()
    df["category"] = df["category"].astype(str).str.strip().str.title()
    df["product"] = df["product"].astype(str).str.strip()
    df["payment_method"] = df["payment_method"].astype(str).str.strip()

    # Exact duplicate removal
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    duplicates_removed = before_dedup - len(df)

    # Parse dates and drop invalid entries
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    before_date = len(df)
    df = df.dropna(subset=["order_date"])
    invalid_dates_removed = before_date - len(df)

    # Enforce valid positive numeric values for quantity and unit_price
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    before_num = len(df)
    df = df[(df["quantity"] > 0) & (df["unit_price"] > 0)]
    invalid_numeric_removed = before_num - len(df)

    # Impute missing discount_pct with 0 and customer_rating with category median
    df["discount_pct"] = pd.to_numeric(df["discount_pct"], errors="coerce")
    missing_discounts = int(df["discount_pct"].isna().sum())
    df["discount_pct"] = df["discount_pct"].fillna(0.0).clip(0.0, 80.0)

    df["customer_rating"] = pd.to_numeric(df["customer_rating"], errors="coerce")
    missing_ratings = int(df["customer_rating"].isna().sum())
    category_medians = df.groupby("category")["customer_rating"].transform("median")
    overall_median = float(df["customer_rating"].median())
    df["customer_rating"] = df["customer_rating"].fillna(category_medians).fillna(overall_median).round(2)

    # Feature engineering using vectorized NumPy operations
    gross = df["quantity"].to_numpy(dtype=float) * df["unit_price"].to_numpy(dtype=float)
    discount_factor = 1.0 - (df["discount_pct"].to_numpy(dtype=float) / 100.0)
    df["gross_revenue"] = np.round(gross, 2)
    df["discount_amount"] = np.round(gross * (1.0 - discount_factor), 2)
    df["net_revenue"] = np.round(gross * discount_factor, 2)
    df["month"] = df["order_date"].dt.to_period("M").astype(str)

    df = df.sort_values("order_date").reset_index(drop=True)

    stats = CleaningStats(
        raw_rows=raw_rows,
        duplicates_removed=duplicates_removed,
        invalid_dates_removed=invalid_dates_removed,
        invalid_numeric_removed=invalid_numeric_removed,
        missing_ratings_imputed=missing_ratings,
        missing_discounts_imputed=missing_discounts,
        cleaned_rows=len(df),
    )
    return df, stats


def compute_insights(df: pd.DataFrame) -> dict[str, Any]:
    """Compute KPIs, NumPy summary statistics, and multi-dimensional aggregations."""
    revenues = df["net_revenue"].to_numpy(dtype=float)

    by_category = (
        df.groupby("category", as_index=False)
        .agg(
            orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            net_revenue=("net_revenue", "sum"),
            avg_rating=("customer_rating", "mean"),
        )
        .sort_values("net_revenue", ascending=False)
    )
    by_category["net_revenue"] = by_category["net_revenue"].round(2)
    by_category["avg_rating"] = by_category["avg_rating"].round(2)

    by_month = (
        df.groupby("month", as_index=False)
        .agg(orders=("order_id", "count"), net_revenue=("net_revenue", "sum"))
        .sort_values("month")
    )
    by_month["net_revenue"] = by_month["net_revenue"].round(2)

    by_region = (
        df.groupby("region", as_index=False)
        .agg(orders=("order_id", "count"), net_revenue=("net_revenue", "sum"))
        .sort_values("net_revenue", ascending=False)
    )
    by_region["net_revenue"] = by_region["net_revenue"].round(2)

    by_payment = (
        df.groupby("payment_method", as_index=False)
        .agg(orders=("order_id", "count"), net_revenue=("net_revenue", "sum"))
        .sort_values("net_revenue", ascending=False)
    )
    by_payment["net_revenue"] = by_payment["net_revenue"].round(2)

    region_category_pivot = pd.pivot_table(
        df,
        values="net_revenue",
        index="region",
        columns="category",
        aggfunc="sum",
        fill_value=0.0,
    ).round(2)

    top_products = (
        df.groupby("product", as_index=False)
        .agg(units_sold=("quantity", "sum"), net_revenue=("net_revenue", "sum"))
        .sort_values("net_revenue", ascending=False)
        .head(5)
    )
    top_products["net_revenue"] = top_products["net_revenue"].round(2)

    return {
        "kpis": {
            "total_orders": int(len(df)),
            "total_units": int(df["quantity"].sum()),
            "total_gross_revenue": round(float(df["gross_revenue"].sum()), 2),
            "total_discounts": round(float(df["discount_amount"].sum()), 2),
            "total_net_revenue": round(float(np.sum(revenues)), 2),
            "average_order_value": round(float(np.mean(revenues)), 2),
            "median_order_value": round(float(np.median(revenues)), 2),
            "std_order_value": round(float(np.std(revenues)), 2),
            "p90_order_value": round(float(np.percentile(revenues, 90)), 2),
            "avg_customer_rating": round(float(df["customer_rating"].mean()), 2),
        },
        "by_category": by_category,
        "by_month": by_month,
        "by_region": by_region,
        "by_payment": by_payment,
        "top_products": top_products,
        "region_category_pivot": region_category_pivot,
    }
