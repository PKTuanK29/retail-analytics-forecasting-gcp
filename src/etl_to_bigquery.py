import argparse
import os
import tempfile
import pandas as pd


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Deduplicate orders and enforce valid date, quantity, and revenue constraints."""
    cleaned = df.drop_duplicates(subset=["order_id"]).copy()
    cleaned["order_date"] = pd.to_datetime(cleaned["order_date"]).dt.date
    cleaned = cleaned[(cleaned["quantity"] > 0) & (cleaned["net_revenue"] >= 0)]
    return cleaned


def upload_to_gcp(
    tables: dict[str, pd.DataFrame],
    bucket_name: str,
    project_id: str,
    dataset_id: str,
) -> None:
    """Stage cleaned Parquet tables in Google Cloud Storage and load them into BigQuery."""
    from google.cloud import bigquery, storage

    storage_client = storage.Client(project=project_id)
    bq_client = bigquery.Client(project=project_id)
    bucket = storage_client.bucket(bucket_name)

    with tempfile.TemporaryDirectory() as tmpdir:
        for table_name, df in tables.items():
            local_parquet = os.path.join(tmpdir, f"{table_name}.parquet")
            df.to_parquet(local_parquet, index=False)

            blob_path = f"staging/{table_name}.parquet"
            bucket.blob(blob_path).upload_from_filename(local_parquet)
            uri = f"gs://{bucket_name}/{blob_path}"
            print(f"Uploaded {table_name} -> {uri}")

            table_id = f"{project_id}.{dataset_id}.{table_name}"
            job_config = bigquery.LoadJobConfig(
                source_format=bigquery.SourceFormat.PARQUET,
                write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
            )
            load_job = bq_client.load_table_from_uri(uri, table_id, job_config=job_config)
            load_job.result()
            print(f"Loaded {load_job.output_rows:,} rows into {table_id}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Retail ETL Pipeline to GCS & BigQuery")
    parser.add_argument("--mode", choices=["local", "gcp"], default="local")
    parser.add_argument("--bucket", default="retail-dw-staging-bucket")
    parser.add_argument("--project", default="your-gcp-project-id")
    parser.add_argument("--dataset", default="retail_dw")
    args = parser.parse_args()

    raw_orders_path = "data/fact_orders.csv"
    raw_customers_path = "data/dim_customers.csv"
    raw_products_path = "data/dim_products.csv"

    for path in (raw_orders_path, raw_customers_path, raw_products_path):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing {path}. Run `python data/generate_sample_data.py` first.")

    orders_raw = pd.read_csv(raw_orders_path)
    orders_clean = clean_orders(orders_raw)
    customers_clean = pd.read_csv(raw_customers_path).drop_duplicates(subset=["customer_id"])
    customers_clean["signup_date"] = pd.to_datetime(customers_clean["signup_date"]).dt.date
    products_clean = pd.read_csv(raw_products_path).drop_duplicates(subset=["product_id"])

    print(
        f"Cleaned fact_orders: {len(orders_clean):,} rows "
        f"(removed {len(orders_raw) - len(orders_clean)} invalid/duplicate rows)"
    )

    tables = {
        "fact_orders": orders_clean,
        "dim_customers": customers_clean,
        "dim_products": products_clean,
    }

    if args.mode == "local":
        os.makedirs("data/processed", exist_ok=True)
        for name, df in tables.items():
            out_path = f"data/processed/{name}.parquet"
            df.to_parquet(out_path, index=False)
            print(f"Saved {len(df):,} rows locally -> {out_path}")
    else:
        upload_to_gcp(tables, args.bucket, args.project, args.dataset)


if __name__ == "__main__":
    main()
