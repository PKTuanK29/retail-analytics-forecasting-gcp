# Retail Product Analytics, Customer Segmentation & Revenue Forecasting (GCP + Python + SQL + ML + Tableau)

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Google Cloud](https://img.shields.io/badge/GCP-BigQuery%20%7C%20Cloud%20Storage-4285F4.svg)](https://cloud.google.com/)
[![Scikit-Learn](https://img.shields.io/badge/ML-Scikit--Learn-F7931E.svg)](https://scikit-learn.org/)
[![DuckDB](https://img.shields.io/badge/Local%20SQL-DuckDB-FFF000.svg)](https://duckdb.org/)
[![Tableau](https://img.shields.io/badge/BI-Tableau-E97627.svg)](https://public.tableau.com/)

## 1. Business Context & Problem Statement

Mid-sized retail and e-commerce businesses often struggle with three recurring operational blind spots:
1. **Unbalanced Category Profitability:** High-revenue product categories frequently mask high COGS and fulfillment costs, resulting in thin net margins.
2. **Untargeted Marketing Spend:** Treating all buyers uniformly increases acquisition costs and wastes discount budgets on low-retention segments.
3. **Reactive Inventory & Budget Planning:** Without forward-looking revenue and operating cost forecasts, procurement teams face stockouts during seasonal peaks and overstocking during slow periods.

**Project Objective:** Build an end-to-end analytical pipeline designed for **Google Cloud Platform (BigQuery & Cloud Storage)**—with full local execution via **DuckDB & Parquet**—combined with **Python Machine Learning** and **Tableau BI** extracts to evaluate product category margins, segment customers via **RFM + K-Means**, and forecast monthly revenue and operating costs.

---

## 2. Solution Architecture

```text
+--------------------+      +-----------------------+      +-------------------------+
|  Raw Retail Data   | ---> | Google Cloud Storage  | ---> |    Google BigQuery      |
| (48K Orders, 3K    |      |   (Staging Parquet    |      |  (Star Schema Warehouse |
|  Customers, 125    |      |    Bucket / Local     |      |   & Analytical Views)   |
|  Products)         |      |    Parquet Store)     |      |  [Validated via DuckDB] |
+--------------------+      +-----------------------+      +-------------------------+
                                                                       |
                       +-----------------------------------------------+
                       |                                               |
                       v                                               v
        +-----------------------------+                 +-----------------------------+
        |   Python ML & Analytics     |                 |     Tableau Interactive     |
        | - RFM + K-Means Clustering  |                 |         Dashboards          |
        | - Linear, RF & GBDT         |                 | - Executive Revenue & Cost  |
        |   Revenue/Cost Forecasting  |                 | - Category Margin Matrix    |
        +-----------------------------+                 | - Customer Segment Action   |
                       |                                +-----------------------------+
                       +-------------------> Tableau CSV Extracts & Prediction Tables
```

---

## 3. Data Warehouse Modeling (Google BigQuery & DuckDB)

Transactional records across 36 months (`2023-01-01` to `2025-12-31`) are cleaned in Python and modeled into a **Star Schema** (`retail_dw` dataset):

* **`fact_orders`**: 48,000 order-level records (`order_id`, `order_date`, `customer_id`, `product_id`, `category`, `quantity`, `gross_revenue`, `discount_amount`, `net_revenue`, `cogs`, `shipping_cost`, `net_profit`), partitioned by `order_date` and clustered by `category, customer_id` in BigQuery.
* **`dim_products`**: 125 SKUs across 5 categories (`product_id`, `product_name`, `category`, `sub_category`, `unit_price`, `unit_cost`).
* **`dim_customers`**: 3,000 customer profiles (`customer_id`, `region`, `city`, `acquisition_channel`, `signup_date`).
* **Analytical Views (`sql/01_bigquery_schema_and_views.sql`)**:
  * `vw_category_profitability`: Monthly category revenue, COGS, shipping cost, net profit, and net margin %.
  * `vw_yoy_performance`: Annual KPIs, AOV, and YoY revenue growth using SQL `LAG()` window functions.
  * `vw_product_portfolio_matrix`: 125-SKU BCG-style quadrant classification (`Star`, `Cash Gem`, `Margin Alert`, `Review / Optimize`) via SQL `CROSS JOIN` benchmarks.
  * `vw_regional_channel_performance`: Region × City × Acquisition Channel revenue and profit breakdown.
  * `vw_customer_rfm`: Customer-level Recency, Frequency, Monetary, and `NTILE(5)` RFM scoring using SQL window functions.

---

## 4. Methodology & Executed Analytical Results

### A. Product Category & Cost Structure Analysis

Using `src/run_local_warehouse.py` and `notebooks/01_eda_and_customer_segmentation.ipynb`, net revenue ($10.28M total) was decomposed against COGS and shipping costs:

| Category | Orders | Net Revenue ($) | Total Cost ($) | Net Profit ($) | Revenue Share | Net Margin |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Electronics** | 13,527 | 4,815,024.25 | 3,767,988.84 | 1,047,035.41 | 46.84% | **21.75%** |
| **Home & Living** | 10,658 | 1,984,062.01 | 1,134,382.57 | 849,679.44 | 19.30% | **42.83%** |
| **Sports & Outdoors** | 6,225 | 1,332,377.12 | 845,465.14 | 486,911.98 | 12.96% | **36.54%** |
| **Fashion & Apparel** | 8,158 | 1,206,145.65 | 722,153.51 | 483,992.14 | 11.73% | **40.13%** |
| **Personal Care** | 9,432 | 942,682.16 | 462,893.50 | 479,788.66 | 9.17% | **50.90%** |

* **Key Insight:** *Electronics* generates **46.84%** of top-line net revenue but yields only a **21.75%** net margin due to higher unit cost and shipping expense. Meanwhile, *Personal Care* (**50.90%**) and *Home & Living* (**42.83%**) achieve **1.97x–2.34x higher net margins**.
* **YoY Growth & SKU Portfolio Matrix:** Revenue accelerated from **\$2.88M (2023)** to **\$3.35M (+16.5% YoY, 2024)** and **\$4.05M (+20.6% YoY, 2025)**. Across 125 SKUs, **25 Electronics items** fall into *Margin Alert* (high volume, ~22% margin), while **11 *Star*** and **64 *Cash Gem*** SKUs deliver 42–51% margins. Regionally, **South (\$4.58M)** and **Organic Search (\$3.59M)** lead total profit.

![Category Profitability](docs/images/01_category_profitability.png)

![SKU Portfolio and YoY Growth](docs/images/04_sku_portfolio_and_yoy.png)

### B. Customer Segmentation (RFM + K-Means Clustering)

* Engineered Recency, Frequency, and Monetary features across **2,949 active buyers**, applied `log1p` transformation + `StandardScaler`, and evaluated `k = 2..8`.
* Selected `k = 4` (**Silhouette Score = 0.4692**), uncovering 4 actionable customer personas:

| Segment | Customers | User Share | Revenue Share | Avg Recency (Days) | Avg Frequency | Avg Monetary ($) | Recommended Action |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **Champions** | 463 | 15.7% | **57.4%** | 11.9 | 44.8 | 12,737.0 | VIP loyalty perks & early-access bundles |
| **Loyal Potentials** | 846 | 28.7% | 24.3% | 24.1 | 18.0 | 2,952.9 | Cross-category upsell into Personal Care & Home |
| **At-Risk Regulars** | 885 | 30.0% | 15.9% | 230.8 | 11.2 | 1,849.9 | Automated win-back campaign before day 60 |
| **Low-Value / One-Time** | 755 | 25.6% | 2.4% | 265.3 | 2.8 | 328.1 | Reduce paid retargeting & heavy discounting |

![Customer RFM Segments](docs/images/02_rfm_segments.png)

### C. Monthly Revenue & Operating Cost Forecasting (Machine Learning)

* Engineered category-month lag features (`lag_1`, `lag_2`, `lag_3`, `lag_12`), 3-month rolling means, cyclical month encoding (`sin`/`cos`), Q4 peak flag, and trend index in `notebooks/02_revenue_and_cost_forecasting.ipynb`.
* Evaluated on a strict time-based holdout split (last 6 months: `2025-07` to `2025-12`, 30 category-month test points):

| Model (Monthly Category Revenue) | MAPE (%) | R² | MAE ($) |
| :--- | ---: | ---: | ---: |
| **Baseline (3-Month Moving Avg)** | 17.38% | 0.8779 | 13,785.32 |
| **Random Forest Regressor** | 12.10% | 0.9096 | 10,122.11 |
| **Gradient Boosting Regressor** | 10.50% | 0.9311 | 8,828.31 |
| **Linear Regression (Trend + Seasonality)** | **8.42%** | **0.9745** | **6,346.39** |

* **Operating Cost Forecasting (Gradient Boosting):** Achieved **MAPE = 10.85%** and **R² = 0.9412**.
* **Model Finding:** Linear Regression outperformed tree-based ensembles on the upward-trending test horizon (**51.6%** MAPE reduction over baseline vs. **39.6%** for Gradient Boosting) because tree models bound predictions within historical training leaf ranges during peak growth months.

![Revenue and Cost Forecasting](docs/images/03_revenue_forecasting.png)

---

## 5. Repository Structure

```text
retail-analytics-forecasting-gcp/
├── data/
│   └── generate_sample_data.py              # Reproducible 48K-order retail dataset generator
├── docs/
│   └── images/                              # Generated analysis & model evaluation charts
├── sql/
│   └── 01_bigquery_schema_and_views.sql     # BigQuery DDL, Star Schema & RFM feature queries
├── src/
│   ├── etl_to_bigquery.py                   # Python ETL pipeline: Clean -> Parquet -> GCS -> BigQuery
│   ├── run_local_warehouse.py               # DuckDB local SQL verification & Tableau CSV exporter
│   └── build_tableau_workbook.py            # Generates 4-dashboard storytelling Tableau workbook
├── notebooks/
│   ├── 01_eda_and_customer_segmentation.ipynb   # Category margins, RFM scoring & K-Means clustering
│   └── 02_revenue_and_cost_forecasting.ipynb    # Time-series features & ML forecasting benchmark
├── tableau/
│   ├── data/                                # Pre-exported Tableau CSV extracts
│   └── Retail_Analytics_Dashboard.twb       # 4-page storytelling Tableau workbook
├── requirements.txt
└── README.md
```

---

## 6. How to Run Locally

1. **Clone the repository & create a virtual environment:**
   ```bash
   git clone https://github.com/PKTuanK29/retail-analytics-forecasting-gcp.git
   cd retail-analytics-forecasting-gcp
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Generate the synthetic Star Schema dataset (48,000 orders):**
   ```bash
   python data/generate_sample_data.py
   ```

3. **Run the ETL pipeline (local Parquet mode or GCP BigQuery upload):**
   ```bash
   python src/etl_to_bigquery.py --mode local
   # Optional GCP upload (requires authenticated gcloud/service account):
   # python src/etl_to_bigquery.py --mode gcp --bucket your-gcs-bucket --project your-gcp-project
   ```

4. **Validate SQL Star Schema & export Tableau-ready extracts via DuckDB:**
   ```bash
   python src/run_local_warehouse.py
   ```

5. **Run or inspect the ML Notebooks:**
   Open `notebooks/01_eda_and_customer_segmentation.ipynb` and `notebooks/02_revenue_and_cost_forecasting.ipynb` in Jupyter or VS Code.

---

## 7. Tableau Executive Storytelling Suite

Open `tableau/Retail_Analytics_Dashboard.twb` (connected via relative paths to the 6 pre-exported CSV datasets inside `tableau/data/`) in Tableau Desktop or Tableau Public Desktop to explore 4 storytelling dashboards:
* **1. Executive Story & KPIs:** Headline KPI cards (\$10.28M Net Revenue, \$3.35M Net Profit, 32.6% Blended Margin, 48,000 Orders), YoY growth trajectory, category margin comparison, and 36-month seasonal trend.
* **2. SKU & Regional Matrix:** 125-SKU BCG-style Margin Quadrant scatter (*Star*, *Cash Gem*, *Margin Alert*, *Review*), COGS vs. profit cost structure, and Regional × Acquisition Channel breakdown.
* **3. Customer RFM & Retention:** Pareto revenue concentration (15.7% *Champions* = 57.4% revenue), churn alert on 885 *At-Risk Regulars*, and interactive Recency vs. Monetary lifecycle scatter.
* **4. ML Forecast & Actions:** 6-month holdout Actual vs. GBDT Revenue & Operating Cost tracker paired with concrete Merchandising, CRM, and Inventory recommendations.

---

**Author:** Phan Khac Tuan — Data Science & Business Analytics, University of Economics – The University of Danang (DUE)
