"""CLI entry point running the complete Module 04 data analysis & REST API pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.analyzer import clean_sales_data, compute_insights, load_dataset
from src.api_client import convert_inr_revenue, fetch_exchange_rates
from src.report_generator import write_reports
from src.visualizer import generate_charts


def run_pipeline(input_csv: Path, output_dir: Path, offline: bool = False) -> None:
    print(f"[1/5] Loading raw dataset: {input_csv}")
    raw_df = load_dataset(input_csv)

    print("[2/5] Cleaning & transforming dataset with Pandas/NumPy...")
    cleaned_df, stats = clean_sales_data(raw_df)
    output_dir.mkdir(parents=True, exist_ok=True)
    cleaned_csv = output_dir / "cleaned_sales.csv"
    cleaned_df.to_csv(cleaned_csv, index=False)

    print("[3/5] Computing KPIs and aggregations...")
    insights = compute_insights(cleaned_df)

    print("[4/5] Fetching FX rates from REST API...")
    if offline:
        from src.api_client import FALLBACK_RATES
        rates_payload = dict(FALLBACK_RATES)
    else:
        rates_payload = fetch_exchange_rates("INR", allow_fallback=True)
    converted = convert_inr_revenue(insights["kpis"]["total_net_revenue"], rates_payload)

    print("[5/5] Generating charts and reports...")
    charts = generate_charts(insights, output_dir)
    reports = write_reports(insights, stats, rates_payload, converted, output_dir)

    print("\n=== Pipeline Complete ===")
    print(f"Clean rows:   {stats.cleaned_rows} / {stats.raw_rows}")
    print(f"Net revenue:  ₹{insights['kpis']['total_net_revenue']:,.2f} (API source: {rates_payload['source']})")
    print(f"USD equiv:    ${converted.get('USD', 0):,.2f}")
    print(f"Charts:       {len(charts)} PNG files in {output_dir / 'charts'}")
    print(f"HTML report:  {reports['html']}")
    print(f"MD report:    {reports['markdown']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Codomax Module 04 Data & APIs Pipeline")
    parser.add_argument("--input", type=Path, default=Path("data/sample_sales_raw.csv"))
    parser.add_argument("--output", type=Path, default=Path("outputs"))
    parser.add_argument("--offline", action="store_true", help="Skip live API call and use fallback rates")
    args = parser.parse_args()
    run_pipeline(args.input, args.output, offline=args.offline)


if __name__ == "__main__":
    main()
