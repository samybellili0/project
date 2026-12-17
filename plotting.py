"""Visualization helpers for comparing Before vs After data cleaning."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def _plot_missing_panel(
    ax: plt.Axes,
    columns: list[str],
    counts: pd.Series,
    title: str,
    color: str,
    max_missing: int,
    invert_y: bool = False,
) -> None:
    """Render a horizontal bar chart of missing-value counts for one panel."""
    bars = ax.barh(columns, counts.values, color=color)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel("Number of Missing Cells")
    ax.set_xlim(0, max_missing + 1.2)
    if invert_y:
        ax.invert_yaxis()
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, val in zip(bars, counts.values):
        ax.text(val + 0.1, bar.get_y() + bar.get_height() / 2, str(val), va="center")


def plot_missing_values_comparison(
    raw_df: pd.DataFrame, clean_df: pd.DataFrame, output_path: Path
) -> None:
    """Plot missing value counts per column before and after cleaning."""
    before_missing = raw_df.isna().sum()
    after_missing = clean_df.isna().sum()
    columns = before_missing.index.tolist()
    max_missing = max(int(before_missing.max()), 1)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    _plot_missing_panel(
        axes[0],
        columns,
        before_missing,
        "Before Cleaning: Missing Values per Column",
        "#d9534f",
        max_missing,
        invert_y=True,
    )
    _plot_missing_panel(
        axes[1],
        columns,
        after_missing,
        "After Cleaning: Missing Values per Column",
        "#5cb85c",
        max_missing,
    )

    fig.suptitle(
        f"Online Shopping Dataset: Missing Data Resolution ({int(before_missing.sum())} -> 0 Missing Cells)",
        fontsize=14,
        fontweight="bold",
    )
    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def _plot_category_revenue_panel(
    ax: plt.Axes,
    cat_rev: pd.Series,
    title: str,
    color: str,
    max_cat_rev: float,
) -> None:
    """Render a category revenue bar chart panel."""
    bars = ax.bar(cat_rev.index, cat_rev.values, color=color)
    ax.set_title(title, fontweight="bold")
    ax.set_ylabel("Total Revenue (DZD)")
    ax.set_ylim(0, max_cat_rev)
    ax.tick_params(axis="x", rotation=20)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    cat_offset = max_cat_rev * 0.02
    for bar, val in zip(bars, cat_rev.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + cat_offset,
            f"{val:,.0f} DZD",
            ha="center",
            fontsize=8,
        )


def _plot_monthly_trend_panel(
    ax: plt.Axes,
    month_labels: list[str],
    month_vals: list[float],
    title: str,
    color: str,
    max_month_rev: float,
) -> None:
    """Render a monthly revenue trend line chart panel."""
    ax.plot(month_labels, month_vals, marker="o", linewidth=2.5, color=color)
    ax.set_title(title, fontweight="bold")
    ax.set_ylabel("Total Revenue (DZD)")
    ax.set_ylim(0, max_month_rev)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.margins(x=0.12)
    month_offset = max_month_rev * 0.03
    for x, val in zip(month_labels, month_vals):
        ax.text(x, val + month_offset, f"{val:,.0f} DZD", ha="center", fontsize=8)


def plot_analysis_before_after(
    raw_df: pd.DataFrame, clean_df: pd.DataFrame, output_path: Path
) -> None:
    """Plot category revenue and monthly sales trend before vs after cleaning."""
    raw_cat = raw_df.copy()
    raw_cat["category"] = raw_cat["category"].fillna("Missing")
    before_cat_rev = raw_cat.groupby("category")["total_spent"].sum().sort_values(ascending=False)
    after_cat_rev = clean_df.groupby("category")["total_spent"].sum().sort_values(ascending=False)
    max_cat_rev = max(float(before_cat_rev.max()), float(after_cat_rev.max())) * 1.18

    raw_monthly = (
        raw_df.assign(month=pd.to_datetime(raw_df["order_date"], errors="coerce").dt.to_period("M"))
        .dropna(subset=["month"])
        .groupby("month")["total_spent"]
        .sum()
    )
    clean_monthly = (
        clean_df.assign(month=pd.to_datetime(clean_df["order_date"]).dt.to_period("M"))
        .groupby("month")["total_spent"]
        .sum()
    )
    all_months = sorted(set(raw_monthly.index).union(set(clean_monthly.index)))
    month_labels = [str(m) for m in all_months]
    raw_month_vals = [float(raw_monthly.get(m, 0.0)) for m in all_months]
    clean_month_vals = [float(clean_monthly.get(m, 0.0)) for m in all_months]
    max_month_rev = max(max(raw_month_vals), max(clean_month_vals)) * 1.2

    fig, axes = plt.subplots(2, 2, figsize=(14, 9))

    _plot_category_revenue_panel(
        axes[0, 0], before_cat_rev, "Revenue by Category (Before Cleaning)", "#e07a5f", max_cat_rev
    )
    _plot_category_revenue_panel(
        axes[0, 1], after_cat_rev, "Revenue by Category (After Cleaning)", "#3d9970", max_cat_rev
    )
    _plot_monthly_trend_panel(
        axes[1, 0],
        month_labels,
        raw_month_vals,
        "Monthly Revenue Trend (Before Cleaning)",
        "#e07a5f",
        max_month_rev,
    )
    _plot_monthly_trend_panel(
        axes[1, 1],
        month_labels,
        clean_month_vals,
        "Monthly Revenue Trend (After Cleaning)",
        "#3d9970",
        max_month_rev,
    )

    fig.suptitle("Online Shopping Analysis: Before vs After Data Cleaning", fontsize=15, fontweight="bold")
    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
