"""Automated Test Suite for Sales Performance Dashboard ETL & Reconciliation.

Covers all key test cases and measurable acceptance criteria:
  - Null values (critical quarantine vs non-critical imputation)
  - Duplicate rows
  - Negative amounts (valid returns vs invalid negative errors)
  - Date and currency format errors
  - Region slicer canonicalization & sum parity
  - Top 10 products & Monthly trend parity (Pandas vs SQL)
  - Total sales reconciliation within 0.1%
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from clean_retail_data import (  # noqa: E402
    build_star_schema_tables,
    clean_retail_dataframe,
    run_pipeline,
    verify_sql_reconciliation,
)


class TestRetailCleaningAndReconciliation(unittest.TestCase):
    def test_key_edge_cases_handled_accurately(self) -> None:
        sample = pd.DataFrame([
            # Valid standard row
            {"order_id": "ORD-1", "line_item_no": "1", "order_date": "2025-01-15", "customer_id": "C1", "customer_name": "Alice", "segment": "Consumer", "sales_channel": "Online", "region": " west ", "country": "US", "state_province": "CA", "city": "LA", "product_id": "P1", "product_name": "Laptop", "category": "Technology", "sub_category": "Laptops", "quantity": "1", "unit_price": "1000.00", "discount_pct": "0", "sales_amount": "$1,000.00", "cost_amount": "700.00", "profit_amount": "300.00", "order_status": "Completed"},
            # Exact duplicate of ORD-1
            {"order_id": "ORD-1", "line_item_no": "1", "order_date": "01/15/2025", "customer_id": "C1", "customer_name": "Alice", "segment": "Consumer", "sales_channel": "Online", "region": "WEST", "country": "US", "state_province": "CA", "city": "LA", "product_id": "P1", "product_name": "Laptop", "category": "Technology", "sub_category": "Laptops", "quantity": "1", "unit_price": "1000.00", "discount_pct": "0", "sales_amount": "1000.00", "cost_amount": "700.00", "profit_amount": "300.00", "order_status": "Completed"},
            # Null critical field (missing order_id)
            {"order_id": "", "line_item_no": "1", "order_date": "2025-01-16", "customer_id": "C2", "customer_name": "Bob", "segment": "Corporate", "sales_channel": "Online", "region": "East", "country": "US", "state_province": "NY", "city": "NYC", "product_id": "P2", "product_name": "Chair", "category": "Furniture", "sub_category": "Chairs", "quantity": "1", "unit_price": "200.00", "discount_pct": "0", "sales_amount": "200.00", "cost_amount": "120.00", "profit_amount": "80.00", "order_status": "Completed"},
            # Null non-critical customer fields (should impute & keep)
            {"order_id": "ORD-2", "line_item_no": "1", "order_date": "16-Jan-2025", "customer_id": None, "customer_name": None, "segment": "Consumer", "sales_channel": "In-Store", "region": "e.", "country": "US", "state_province": "NY", "city": "NYC", "product_id": "P2", "product_name": "Chair", "category": "Furniture", "sub_category": "Chairs", "quantity": "2", "unit_price": "200.00", "discount_pct": "0", "sales_amount": "400.00", "cost_amount": "240.00", "profit_amount": "160.00", "order_status": "Completed"},
            # Valid Customer Return (negative sales on Returned order, positive unit price)
            {"order_id": "ORD-3", "line_item_no": "1", "order_date": "2025-02-01", "customer_id": "C3", "customer_name": "Cara", "segment": "Consumer", "sales_channel": "Online", "region": "SOUTH-US", "country": "US", "state_province": "FL", "city": "Miami", "product_id": "P2", "product_name": "Chair", "category": "Furniture", "sub_category": "Chairs", "quantity": "-1", "unit_price": "200.00", "discount_pct": "0", "sales_amount": "-200.00", "cost_amount": "-120.00", "profit_amount": "-80.00", "order_status": "Returned"},
            # Invalid negative amount on Completed order -> Quarantine
            {"order_id": "ORD-4", "line_item_no": "1", "order_date": "2025-02-02", "customer_id": "C4", "customer_name": "Dan", "segment": "Consumer", "sales_channel": "Online", "region": "Central", "country": "US", "state_province": "IL", "city": "Chicago", "product_id": "P1", "product_name": "Laptop", "category": "Technology", "sub_category": "Laptops", "quantity": "1", "unit_price": "-500.00", "discount_pct": "0", "sales_amount": "-500.00", "cost_amount": "300.00", "profit_amount": "-800.00", "order_status": "Completed"},
            # Invalid date format -> Quarantine
            {"order_id": "ORD-5", "line_item_no": "1", "order_date": "2025-02-30", "customer_id": "C5", "customer_name": "Eva", "segment": "Consumer", "sales_channel": "Online", "region": "West", "country": "US", "state_province": "CA", "city": "LA", "product_id": "P1", "product_name": "Laptop", "category": "Technology", "sub_category": "Laptops", "quantity": "1", "unit_price": "1000.00", "discount_pct": "0", "sales_amount": "1000.00", "cost_amount": "700.00", "profit_amount": "300.00", "order_status": "Completed"},
            # Invalid amount string -> Quarantine
            {"order_id": "ORD-6", "line_item_no": "1", "order_date": "2025-02-05", "customer_id": "C6", "customer_name": "Frank", "segment": "Consumer", "sales_channel": "Online", "region": "West", "country": "US", "state_province": "CA", "city": "LA", "product_id": "P1", "product_name": "Laptop", "category": "Technology", "sub_category": "Laptops", "quantity": "1", "unit_price": "1000.00", "discount_pct": "0", "sales_amount": "ERROR", "cost_amount": "700.00", "profit_amount": "300.00", "order_status": "Completed"},
        ])

        clean_df, quarantine_df, counters = clean_retail_dataframe(sample)

        self.assertEqual(len(clean_df), 3)  # ORD-1, ORD-2, ORD-3
        self.assertEqual(len(quarantine_df), 5)
        self.assertEqual(counters["duplicate_rows_removed"], 1)
        self.assertEqual(counters["null_critical_rows"], 1)
        self.assertEqual(counters["null_non_critical_imputed"], 1)
        self.assertEqual(counters["invalid_negative_amount_rows"], 1)
        self.assertEqual(counters["invalid_date_rows"], 1)
        self.assertEqual(counters["invalid_amount_format_rows"], 1)
        self.assertEqual(counters["valid_return_rows"], 1)

        # Verify region slicer canonicalization & imputed customer
        self.assertEqual(set(clean_df["region"].unique()), {"West", "East", "South"})
        self.assertIn("CUST-UNKNOWN", set(clean_df["customer_id"]))
        self.assertAlmostEqual(float(clean_df["net_sales_amount"].sum()), 1200.00, places=2)

    def test_end_to_end_pipeline_reconciliation_and_acceptance_criteria(self) -> None:
        raw_csv = PROJECT_ROOT / "data" / "raw" / "kaggle_retail_sales.csv"
        self.assertTrue(raw_csv.exists(), "Sample raw Kaggle retail CSV must exist.")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            metrics = run_pipeline(
                input_csv=raw_csv,
                output_dir=tmp / "processed",
                quarantine_dir=tmp / "quarantine",
                reports_dir=tmp / "reports",
            )

            self.assertTrue(metrics.reconciliation_passed)
            self.assertLessEqual(metrics.reconciliation_variance_pct, 0.1)
            self.assertGreaterEqual(metrics.valid_row_count, 5000)
            self.assertEqual(metrics.duplicate_rows_removed, 15)
            self.assertGreaterEqual(metrics.null_critical_rows, 8)
            self.assertEqual(metrics.invalid_date_rows, 5)
            self.assertEqual(metrics.invalid_negative_amount_rows, 6)

            # Verify Star Schema tables, Top 10, Monthly Trend, and Region Slicer parity
            clean_df = pd.read_csv(tmp / "processed" / "cleaned_retail_sales.csv")
            clean_df["order_date"] = pd.to_datetime(clean_df["order_date"])
            star = build_star_schema_tables(clean_df)
            recon = verify_sql_reconciliation(star, clean_df)

            self.assertTrue(recon["top10_match"])
            self.assertEqual(len(recon["sql_top10"]), 10)
            self.assertEqual(len(recon["sql_monthly"]), 24)  # 24 months 2024-01..2025-12
            self.assertEqual(
                set(star["dim_region"]["region_name"].unique()),
                {"West", "East", "Central", "South"},
            )
            regional_sum = round(float(recon["sql_regional"]["net_sales"].sum()), 2)
            self.assertAlmostEqual(regional_sum, metrics.cleaned_net_sales, places=2)


if __name__ == "__main__":
    unittest.main()
