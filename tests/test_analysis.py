"""Tests for Module 04 Data Cleaning, Analysis, API Client, and Report Generation."""

from pathlib import Path
import tempfile

from src.analyzer import clean_sales_data, compute_insights, load_dataset
from src.api_client import FALLBACK_RATES, convert_inr_revenue
from src.report_generator import write_reports
from src.visualizer import generate_charts


SAMPLE_CSV = Path(__file__).resolve().parent.parent / "data" / "sample_sales_raw.csv"


def test_clean_sales_removes_bad_rows_and_imputes() -> None:
    raw = load_dataset(SAMPLE_CSV)
    cleaned, stats = clean_sales_data(raw)

    assert stats.duplicates_removed == 1
    assert stats.invalid_dates_removed == 1
    assert stats.invalid_numeric_removed == 1
    assert stats.missing_ratings_imputed == 2
    assert stats.missing_discounts_imputed == 1
    assert cleaned["customer_rating"].isna().sum() == 0
    assert cleaned["discount_pct"].isna().sum() == 0
    assert (cleaned["net_revenue"] > 0).all()
    assert cleaned["region"].isin(["North", "South", "East", "West"]).all()


def test_insights_and_fx_conversion() -> None:
    raw = load_dataset(SAMPLE_CSV)
    cleaned, _ = clean_sales_data(raw)
    insights = compute_insights(cleaned)

    assert insights["kpis"]["total_orders"] == len(cleaned)
    assert insights["kpis"]["total_net_revenue"] < insights["kpis"]["total_gross_revenue"]
    converted = convert_inr_revenue(insights["kpis"]["total_net_revenue"], FALLBACK_RATES)
    assert "USD" in converted and converted["USD"] > 0


def test_end_to_end_outputs() -> None:
    raw = load_dataset(SAMPLE_CSV)
    cleaned, stats = clean_sales_data(raw)
    insights = compute_insights(cleaned)
    converted = convert_inr_revenue(insights["kpis"]["total_net_revenue"], FALLBACK_RATES)

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        charts = generate_charts(insights, out)
        reports = write_reports(insights, stats, FALLBACK_RATES, converted, out)
        assert len(charts) == 4
        assert all(p.exists() and p.stat().st_size > 1000 for p in charts)
        assert reports["html"].exists()
        assert reports["markdown"].exists()
        assert reports["json"].exists()
