"""Solve missing-data issues in the online shopping dataset and plot Before vs After."""

from pathlib import Path
import pandas as pd

from cleaning import clean_dataset
from plotting import plot_analysis_before_after, plot_missing_values_comparison


def print_dataset_summary(heading: str, df: pd.DataFrame, revenue_label: str) -> None:
    """Print dataset shape, missing-value counts, and total revenue."""
    print(f"=== {heading} ===")
    print(f"Shape: {df.shape}")
    print(f"Total missing elements: {int(df.isna().sum().sum())}")
    print("Missing per column:\n", df.isna().sum(), sep="")
    print(f"{revenue_label}: {df['total_spent'].sum():,.2f} DZD")


def main() -> None:
    project_dir = Path(__file__).resolve().parent
    before_path = project_dir / "online_shopping_before.csv"
    after_path = project_dir / "online_shopping_after.csv"
    missing_plot_path = project_dir / "plot_missing_values_before_after.png"
    analysis_plot_path = project_dir / "plot_shopping_analysis_before_after.png"

    raw_df = pd.read_csv(before_path)
    print_dataset_summary("BEFORE CLEANING", raw_df, "Recorded revenue before cleaning")
    print()

    clean_df = clean_dataset(raw_df)
    clean_df.to_csv(after_path, index=False)

    print_dataset_summary("AFTER CLEANING", clean_df, "Complete revenue after cleaning")
    print(f"Saved cleaned CSV to: {after_path}")

    plot_missing_values_comparison(raw_df, clean_df, missing_plot_path)
    plot_analysis_before_after(raw_df, clean_df, analysis_plot_path)
    print(f"Saved plots:\n  - {missing_plot_path}\n  - {analysis_plot_path}")


if __name__ == "__main__":
    main()
