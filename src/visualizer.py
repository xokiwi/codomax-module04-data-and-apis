"""Matplotlib chart generation for sales performance insights."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


PALETTE = ["#2563EB", "#7C3AED", "#0D9488", "#F59E0B", "#EF4444"]


def _style_axes(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)


def generate_charts(insights: dict[str, Any], output_dir: str | Path) -> list[Path]:
    """Render four high-resolution analytical charts to disk."""
    charts_dir = Path(output_dir) / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    # 1. Revenue by Category (horizontal bar)
    cat_df = insights["by_category"].sort_values("net_revenue")
    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.barh(cat_df["category"], cat_df["net_revenue"], color=PALETTE[: len(cat_df)])
    ax.set_title("Net Revenue by Product Category (INR)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Net Revenue (INR)")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, value in zip(bars, cat_df["net_revenue"]):
        ax.text(value + 500, bar.get_y() + bar.get_height() / 2, f"₹{value:,.0f}", va="center", fontsize=9)
    fig.tight_layout()
    p1 = charts_dir / "revenue_by_category.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    saved.append(p1)

    # 2. Monthly Revenue Trend (line + markers)
    month_df = insights["by_month"]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(month_df["month"], month_df["net_revenue"], marker="o", linewidth=2.5, markersize=8, color="#2563EB")
    ax.fill_between(month_df["month"], month_df["net_revenue"], alpha=0.12, color="#2563EB")
    for x, y in zip(month_df["month"], month_df["net_revenue"]):
        ax.text(x, y + max(month_df["net_revenue"]) * 0.03, f"₹{y:,.0f}", ha="center", fontsize=9)
    ax.set_title("Monthly Net Revenue Trend (H2 2026)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Net Revenue (INR)")
    _style_axes(ax)
    fig.tight_layout()
    p2 = charts_dir / "monthly_trend.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    saved.append(p2)

    # 3. Region × Category Heatmap
    pivot = insights["region_category_pivot"]
    data = pivot.to_numpy(dtype=float)
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    im = ax.imshow(data, cmap="Blues", aspect="auto")
    ax.set_xticks(np.arange(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns, rotation=15, ha="right")
    ax.set_yticks(np.arange(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    threshold = data.max() * 0.55 if data.size else 0
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            color = "white" if data[i, j] > threshold else "#0F172A"
            ax.text(j, i, f"₹{data[i, j]:,.0f}", ha="center", va="center", color=color, fontsize=9)
    ax.set_title("Revenue Heatmap: Region vs. Category", fontsize=13, fontweight="bold", pad=12)
    fig.colorbar(im, ax=ax, label="Net Revenue (INR)")
    fig.tight_layout()
    p3 = charts_dir / "regional_heatmap.png"
    fig.savefig(p3, dpi=150)
    plt.close(fig)
    saved.append(p3)

    # 4. Payment Method Distribution (donut chart)
    pay_df = insights["by_payment"]
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    wedges, texts, autotexts = ax.pie(
        pay_df["net_revenue"],
        labels=pay_df["payment_method"],
        autopct="%1.1f%%",
        startangle=140,
        colors=PALETTE[: len(pay_df)],
        pctdistance=0.78,
        wedgeprops={"width": 0.44, "edgecolor": "white"},
    )
    for txt in autotexts:
        txt.set_fontsize(9)
        txt.set_fontweight("bold")
    ax.set_title("Revenue Share by Payment Method", fontsize=13, fontweight="bold", pad=12)
    fig.tight_layout()
    p4 = charts_dir / "payment_distribution.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    saved.append(p4)

    return saved
