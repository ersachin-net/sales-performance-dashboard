"""Optional Python -> Oracle Database loader using `oracledb` (Thin mode).

Loads `data/processed/cleaned_retail_sales.csv` into `STG_RETAIL_SALES` in bulk,
then executes `02_load_staging_and_merge.sql` and `05_reconciliation_checks.sql`
if requested. Requires `pip install oracledb` and valid Oracle connection env vars:
  ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN (e.g. localhost:1521/FREEPDB1)
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]


def load_to_oracle(csv_path: Path, run_merge: bool = True) -> None:
    try:
        import oracledb  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "The 'oracledb' package is not installed. Run: pip install oracledb"
        ) from exc

    user = os.environ.get("ORACLE_USER")
    password = os.environ.get("ORACLE_PASSWORD")
    dsn = os.environ.get("ORACLE_DSN")
    if not all([user, password, dsn]):
        raise SystemExit(
            "Missing ORACLE_USER, ORACLE_PASSWORD, or ORACLE_DSN environment variables."
        )

    df = pd.read_csv(csv_path)
    df["order_date"] = pd.to_datetime(df["order_date"]).dt.to_pydatetime()

    insert_sql = """
        INSERT INTO stg_retail_sales (
            order_id, line_item_no, order_date, customer_id, customer_name,
            segment, sales_channel, region, country, state_province, city,
            product_id, product_name, category, sub_category, quantity,
            unit_price, discount_pct, gross_amount, net_sales_amount,
            cost_amount, profit_amount, is_return
        ) VALUES (
            :1, :2, :3, :4, :5,
            :6, :7, :8, :9, :10, :11,
            :12, :13, :14, :15, :16,
            :17, :18, :19, :20,
            :21, :22, :23
        )
    """

    cols = [
        "order_id", "line_item_no", "order_date", "customer_id", "customer_name",
        "segment", "sales_channel", "region", "country", "state_province", "city",
        "product_id", "product_name", "category", "sub_category", "quantity",
        "unit_price", "discount_pct", "gross_amount", "net_sales_amount",
        "cost_amount", "profit_amount", "is_return",
    ]
    records = list(df[cols].itertuples(index=False, name=None))

    with oracledb.connect(user=user, password=password, dsn=dsn) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE stg_retail_sales")
            cur.executemany(insert_sql, records, batcherrors=False)
            conn.commit()
            print(f"Loaded {len(records):,} rows into STG_RETAIL_SALES.")

            if run_merge:
                sql_dir = BASE_DIR / "sql" / "oracle"
                for script_name in ["02_load_staging_and_merge.sql", "05_reconciliation_checks.sql"]:
                    raw_sql = (sql_dir / script_name).read_text(encoding="utf-8")
                    for stmt in [s.strip() for s in raw_sql.split(";") if s.strip()]:
                        if stmt.upper().startswith(("SELECT", "WITH")):
                            cur.execute(stmt)
                            rows = cur.fetchall()
                            print(f"[{script_name}] Query rows: {rows}")
                        elif stmt.upper() != "COMMIT":
                            cur.execute(stmt)
                    conn.commit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load cleaned retail CSV into Oracle DB.")
    parser.add_argument(
        "--csv",
        type=Path,
        default=BASE_DIR / "data" / "processed" / "cleaned_retail_sales.csv",
    )
    parser.add_argument("--no-merge", action="store_true")
    args = parser.parse_args()
    load_to_oracle(args.csv, run_merge=not args.no_merge)
