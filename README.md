
## 1. Theme Definition: Online Shopping Analysis
**Online Shopping Analysis** is the process of examining e-commerce transaction data—such as orders, product categories, quantities, prices, payment methods, and customer ratings—to uncover purchasing trends, measure revenue performance, and support better business decisions. Real-world shopping datasets often suffer from missing ("disappeared") entries caused by logging glitches or incomplete checkout forms, so cleaning the data before analysis is essential for accurate results.

## 2. Introduction to Pandas and Matplotlib
- **Pandas**: A fast, flexible Python library for data manipulation and analysis. It provides the `DataFrame` structure to load CSV files, inspect missing values (`isna()`), compute group statistics, and clean or export datasets.
- **Matplotlib**: A foundational Python plotting library used to create static, publication-quality visualizations—such as bar charts and line graphs—making it easy to compare raw and cleaned datasets visually.

## 3. Project Files
- `generate_dataset.py` — Generates a 30-row sample online shopping dataset (`online_shopping_before.csv`) with prices in **DZD (Algerian Dinars)** and 23 deliberately missing cells across dates, categories, quantities, unit prices, total spending, payment methods, and ratings.
- `online_shopping_before.csv` — Raw dataset **before** cleaning (contains missing elements).
- `cleaning.py` — Data cleaning and missing-value recovery helpers (`clean_dataset` and column-specific repair functions).
- `plotting.py` — Matplotlib plotting functions for Before vs After missing-value and revenue comparisons.
- `solve_and_plot.py` — Main entry point that loads `online_shopping_before.csv`, runs cleaning, exports `online_shopping_after.csv`, and generates Before vs After plots.
- `online_shopping_after.csv` — Cleaned dataset **after** solving all missing elements (`0` missing cells).
- `plot_missing_values_before_after.png` — Bar chart comparing missing value counts per column before and after cleaning.
- `plot_shopping_analysis_before_after.png` — 2x2 comparison of category revenue and monthly revenue trends before vs after cleaning.

## 4. How the Missing Data Problem Is Solved
In `cleaning.py` (invoked by `solve_and_plot.py`), each column type is repaired using an appropriate strategy:
1. **Categories (`category`)**: Recovered by mapping `product` names to known categories (with mode fallback).
2. **Financial Columns (`unit_price`, `quantity`, `total_spent`)**:
   - Missing `unit_price` is recovered from `total_spent / quantity` (or product/category median).
   - Missing `quantity` is recovered from `total_spent / unit_price` (or median).
   - Missing `total_spent` is recomputed as `quantity * unit_price`.
3. **Order Dates (`order_date`)**: Interpolated linearly across chronological orders.
4. **Payment Methods (`payment_method`)**: Filled with the most frequent payment method (mode).
5. **Ratings (`rating`)**: Imputed using each category's average rating.

