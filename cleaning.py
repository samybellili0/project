"""Data cleaning and missing-value recovery utilities for the online shopping dataset."""

import pandas as pd


CATALOG_CATEGORIES = {
    "Wireless Headphones": "Electronics",
    "USB-C Hub": "Electronics",
    "Smart Watch": "Electronics",
    "Running Shoes": "Sports",
    "Yoga Mat": "Sports",
    "Resistance Bands": "Sports",
    "Denim Jacket": "Clothing",
    "Cotton Hoodie": "Clothing",
    "Sneakers": "Clothing",
    "Coffee Maker": "Home & Kitchen",
    "Air Fryer": "Home & Kitchen",
    "Ceramic Mug Set": "Home & Kitchen",
    "Face Serum": "Beauty",
    "Moisturizer Cream": "Beauty",
    "Sunscreen SPF 50": "Beauty",
}


def fill_categories(df: pd.DataFrame) -> pd.DataFrame:
    """Recover missing categories using observed product mappings, catalog lookup, then mode."""
    observed_mapping = (
        df.dropna(subset=["product", "category"])
        .drop_duplicates(subset=["product"])
        .set_index("product")["category"]
        .to_dict()
    )
    product_to_category = {**CATALOG_CATEGORIES, **observed_mapping}
    df["category"] = df["category"].fillna(df["product"].map(product_to_category))
    df["category"] = df["category"].fillna(df["category"].mode()[0])
    return df


def recover_financial_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Recover missing unit_price, quantity, and total_spent using math relationships and medians."""
    # 1. Recover unit_price from total_spent / quantity, else product or category median
    mask_price = df["unit_price"].isna() & df["total_spent"].notna() & df["quantity"].notna()
    df.loc[mask_price, "unit_price"] = (
        df.loc[mask_price, "total_spent"] / df.loc[mask_price, "quantity"]
    ).round(2)
    df["unit_price"] = df["unit_price"].fillna(
        df.groupby("product")["unit_price"].transform("median")
    )
    df["unit_price"] = df["unit_price"].fillna(
        df.groupby("category")["unit_price"].transform("median")
    )
    df["unit_price"] = df["unit_price"].fillna(df["unit_price"].median()).round(2)

    # 2. Recover quantity from total_spent / unit_price, else overall median
    mask_qty = df["quantity"].isna() & df["total_spent"].notna() & df["unit_price"].notna()
    df.loc[mask_qty, "quantity"] = (
        df.loc[mask_qty, "total_spent"] / df.loc[mask_qty, "unit_price"]
    ).round()
    df["quantity"] = df["quantity"].fillna(df["quantity"].median()).round().astype(int)

    # 3. Recover total_spent from quantity * unit_price
    mask_total = df["total_spent"].isna()
    df.loc[mask_total, "total_spent"] = (
        df.loc[mask_total, "quantity"] * df.loc[mask_total, "unit_price"]
    ).round(2)
    df["total_spent"] = df["total_spent"].round(2)
    return df


def fill_order_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Interpolate missing order dates chronologically."""
    dates = pd.to_datetime(df["order_date"], errors="coerce")
    epoch_days = (dates - pd.Timestamp("1970-01-01")).dt.total_seconds() / 86400.0
    interpolated_days = epoch_days.interpolate(method="linear").round()
    interpolated_dates = pd.Timestamp("1970-01-01") + pd.to_timedelta(interpolated_days, unit="D")
    df["order_date"] = interpolated_dates.dt.strftime("%Y-%m-%d")
    return df


def fill_categorical_and_ratings(df: pd.DataFrame) -> pd.DataFrame:
    """Fill missing payment methods with mode and missing ratings with category mean."""
    df["payment_method"] = df["payment_method"].fillna(df["payment_method"].mode()[0])
    category_mean_rating = df.groupby("category")["rating"].transform("mean")
    df["rating"] = df["rating"].fillna(category_mean_rating)
    df["rating"] = df["rating"].fillna(df["rating"].mean()).round(1)
    return df


def clean_dataset(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Apply the full cleaning pipeline without mutating the input DataFrame."""
    df = raw_df.copy()
    df = fill_categories(df)
    df = recover_financial_columns(df)
    df = fill_order_dates(df)
    df = fill_categorical_and_ratings(df)
    return df
