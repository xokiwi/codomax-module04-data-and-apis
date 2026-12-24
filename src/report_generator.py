"""Automated Markdown, HTML, and JSON report generation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .analyzer import CleaningStats


def _df_to_markdown_table(df) -> str:
    cols = list(df.columns)
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    rows = []
    for _, row in df.iterrows():
        cells = [f"{v:,.2f}" if isinstance(v, float) else str(v) for v in row]
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join([header, sep, *rows])


def write_reports(
    insights: dict[str, Any],
    stats: CleaningStats,
    rates_payload: dict[str, Any],
    converted_revenue: dict[str, float],
    output_dir: str | Path,
) -> dict[str, Path]:
    """Generate structured Markdown, HTML, and JSON reports."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    kpis = insights["kpis"]

    md_lines = [
        "# Sales Data & REST API Analysis Report",
        "",
        "Generated automatically by **Codomax Module 04 — Python Data & APIs**.",
        "",
        "## 1. Data Cleaning Summary",
        "",
        f"- Raw rows loaded: **{stats.raw_rows}**",
        f"- Duplicate order IDs removed: **{stats.duplicates_removed}**",
        f"- Invalid dates removed: **{stats.invalid_dates_removed}**",
        f"- Invalid numeric rows removed: **{stats.invalid_numeric_removed}**",
        f"- Missing ratings imputed (category median): **{stats.missing_ratings_imputed}**",
        f"- Missing discounts imputed (0%): **{stats.missing_discounts_imputed}**",
        f"- Clean rows analyzed: **{stats.cleaned_rows}**",
        "",
        "## 2. Executive KPIs",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Total Orders | {kpis['total_orders']} |",
        f"| Total Units Sold | {kpis['total_units']} |",
        f"| Gross Revenue | ₹{kpis['total_gross_revenue']:,.2f} |",
        f"| Total Discounts | ₹{kpis['total_discounts']:,.2f} |",
        f"| **Net Revenue** | **₹{kpis['total_net_revenue']:,.2f}** |",
        f"| Average Order Value | ₹{kpis['average_order_value']:,.2f} |",
        f"| Median Order Value | ₹{kpis['median_order_value']:,.2f} |",
        f"| Std Dev Order Value | ₹{kpis['std_order_value']:,.2f} |",
        f"| 90th Percentile Order Value | ₹{kpis['p90_order_value']:,.2f} |",
        f"| Average Customer Rating | {kpis['avg_customer_rating']:.2f} / 5.00 |",
        "",
        "## 3. Global Revenue Conversion (REST API)",
        "",
        f"- Rate Source: `{rates_payload['source']}` (Base: `{rates_payload['base_code']}`)",
        f"- Last Updated: `{rates_payload['time_last_update_utc']}`",
        "",
        "| Currency | Rate (per 1 INR) | Converted Net Revenue |",
        "| --- | --- | --- |",
    ]
    for code, amount in converted_revenue.items():
        rate = rates_payload["rates"][code]
        md_lines.append(f"| {code} | {rate} | {amount:,.2f} {code} |")

    md_lines.extend([
        "",
        "## 4. Revenue by Category",
        "",
        _df_to_markdown_table(insights["by_category"]),
        "",
        "## 5. Monthly Trend",
        "",
        _df_to_markdown_table(insights["by_month"]),
        "",
        "## 6. Top 5 Products",
        "",
        _df_to_markdown_table(insights["top_products"]),
        "",
        "## 7. Generated Visualizations",
        "",
        "![Revenue by Category](charts/revenue_by_category.png)",
        "![Monthly Trend](charts/monthly_trend.png)",
        "![Regional Heatmap](charts/regional_heatmap.png)",
        "![Payment Distribution](charts/payment_distribution.png)",
        "",
    ])

    md_path = out / "analysis_report.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    # Styled standalone HTML report
    cat_html = insights["by_category"].to_html(index=False, classes="tbl")
    top_html = insights["top_products"].to_html(index=False, classes="tbl")
    fx_rows = "".join(
        f"<tr><td>{code}</td><td>{rates_payload['rates'][code]}</td><td>{amount:,.2f} {code}</td></tr>"
        for code, amount in converted_revenue.items()
    )
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Codomax Module 04 — Sales & API Report</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; margin: 0; background: #F8FAFC; color: #0F172A; }}
  .wrap {{ max-width: 1040px; margin: 0 auto; padding: 32px 20px; }}
  h1 {{ margin-top: 0; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin: 20px 0 28px; }}
  .card {{ background: #fff; border: 1px solid #E2E8F0; border-radius: 12px; padding: 16px; }}
  .label {{ color: #64748B; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }}
  .value {{ font-size: 22px; font-weight: 700; margin-top: 6px; }}
  .tbl {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px; overflow: hidden; margin-bottom: 24px; }}
  .tbl th, .tbl td {{ padding: 10px 12px; border-bottom: 1px solid #E2E8F0; text-align: left; font-size: 14px; }}
  .tbl th {{ background: #1E293B; color: #fff; }}
  .charts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 16px; }}
  .charts img {{ width: 100%; border-radius: 10px; border: 1px solid #E2E8F0; background: #fff; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Codomax Module 04 — Data & API Analysis Report</h1>
  <p>Cleaned <strong>{stats.cleaned_rows}</strong> valid orders from <strong>{stats.raw_rows}</strong> raw rows (API source: <code>{rates_payload['source']}</code>).</p>
  <div class="grid">
    <div class="card"><div class="label">Net Revenue</div><div class="value">₹{kpis['total_net_revenue']:,.2f}</div></div>
    <div class="card"><div class="label">Total Orders</div><div class="value">{kpis['total_orders']}</div></div>
    <div class="card"><div class="label">Avg Order Value</div><div class="value">₹{kpis['average_order_value']:,.2f}</div></div>
    <div class="card"><div class="label">Avg Rating</div><div class="value">{kpis['avg_customer_rating']:.2f} / 5</div></div>
  </div>
  <h2>Category Performance</h2>{cat_html}
  <h2>Top 5 Products</h2>{top_html}
  <h2>Currency Conversion (REST API)</h2>
  <table class="tbl"><thead><tr><th>Currency</th><th>Rate</th><th>Converted Revenue</th></tr></thead><tbody>{fx_rows}</tbody></table>
  <h2>Visualizations</h2>
  <div class="charts">
    <img src="charts/revenue_by_category.png" alt="Revenue by Category">
    <img src="charts/monthly_trend.png" alt="Monthly Trend">
    <img src="charts/regional_heatmap.png" alt="Regional Heatmap">
    <img src="charts/payment_distribution.png" alt="Payment Distribution">
  </div>
</div>
</body>
</html>"""
    html_path = out / "analysis_report.html"
    html_path.write_text(html, encoding="utf-8")

    summary = {
        "cleaning": stats.to_dict(),
        "kpis": kpis,
        "exchange_rates": rates_payload,
        "converted_net_revenue": converted_revenue,
    }
    json_path = out / "summary.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    return {"markdown": md_path, "html": html_path, "json": json_path}
