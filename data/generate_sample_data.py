import os
import numpy as np
import pandas as pd


def generate_retail_data(n_customers: int = 3000, n_orders: int = 48000, seed: int = 42) -> None:
    """Generate realistic synthetic retail star-schema tables with seasonal trends and customer tiers."""
    rng = np.random.default_rng(seed)
    out_dir = os.path.dirname(os.path.abspath(__file__))

    # 1. Customers with latent behavioral cohorts (creates realistic RFM separation)
    regions_cities = {
        "South": ["Ho Chi Minh City", "Can Tho", "Binh Duong"],
        "Central": ["Da Nang", "Hue", "Nha Trang"],
        "North": ["Hanoi", "Hai Phong", "Quang Ninh"],
    }
    region_list = rng.choice(["South", "Central", "North"], size=n_customers, p=[0.42, 0.33, 0.25])
    cities = [rng.choice(regions_cities[r]) for r in region_list]
    channels = ["Organic Search", "Social Ads", "Direct", "Email Marketing"]

    # Latent customer tiers: VIP (15%), Regular (30%), Lapsed/At-Risk (25%), Occasional (30%)
    tiers = rng.choice(
        ["VIP", "Regular", "AtRisk", "Occasional"],
        size=n_customers,
        p=[0.15, 0.30, 0.25, 0.30],
    )

    customers = pd.DataFrame(
        {
            "customer_id": [f"CUST_{i:05d}" for i in range(1, n_customers + 1)],
            "region": region_list,
            "city": cities,
            "acquisition_channel": rng.choice(channels, size=n_customers, p=[0.35, 0.30, 0.20, 0.15]),
            "signup_date": pd.to_datetime("2022-06-01")
            + pd.to_timedelta(rng.integers(0, 540, size=n_customers), unit="D"),
        }
    )

    # 2. Products across 5 categories with distinct cost/margin structures
    categories = {
        "Electronics": {
            "subs": ["Audio", "Smart Accessories", "Peripherals"],
            "price": 135.0,
            "cost": 96.0,
            "ship": 8.5,
            "weight": 0.28,
        },
        "Home & Living": {
            "subs": ["Lighting", "Kitchen", "Storage"],
            "price": 68.0,
            "cost": 35.0,
            "ship": 4.2,
            "weight": 0.22,
        },
        "Personal Care": {
            "subs": ["Skincare", "Haircare", "Wellness"],
            "price": 38.0,
            "cost": 16.5,
            "ship": 2.8,
            "weight": 0.20,
        },
        "Fashion & Apparel": {
            "subs": ["Casualwear", "Footwear", "Bags"],
            "price": 54.0,
            "cost": 29.0,
            "ship": 3.8,
            "weight": 0.17,
        },
        "Sports & Outdoors": {
            "subs": ["Fitness", "Cycling", "Camping"],
            "price": 82.0,
            "cost": 47.0,
            "ship": 5.0,
            "weight": 0.13,
        },
    }

    products_list = []
    pid = 1
    for cat, cfg in categories.items():
        for i in range(25):
            mult = rng.uniform(0.75, 1.45)
            sub = cfg["subs"][i % len(cfg["subs"])]
            products_list.append(
                {
                    "product_id": f"PROD_{pid:04d}",
                    "product_name": f"{sub} Item {pid:03d}",
                    "category": cat,
                    "sub_category": sub,
                    "unit_price": round(cfg["price"] * mult, 2),
                    "unit_cost": round(cfg["cost"] * mult, 2),
                }
            )
            pid += 1
    products = pd.DataFrame(products_list)

    # Map product selection probabilities by category weight
    cat_weights = products["category"].map({k: v["weight"] for k, v in categories.items()}).values
    cat_weights = cat_weights / cat_weights.sum()

    # 3. Orders over 36 months (2023-01-01 to 2025-12-31) with clear growth trend + seasonality
    date_range = pd.date_range("2023-01-01", "2025-12-31", freq="D")
    n_days = len(date_range)
    t_idx = np.arange(n_days) / n_days

    # Annual seasonality + steady growth trend
    seasonal = np.array(
        [
            1.45
            if d.month in (11, 12)
            else (1.18 if d.month in (6, 7) else (0.85 if d.month in (2, 3) else 1.0))
            for d in date_range
        ]
    )
    trend = 0.80 + 0.45 * t_idx
    day_probs = (seasonal * trend) / np.sum(seasonal * trend)

    # Sample order dates from smooth business demand curve (trend + seasonality)
    order_dates = rng.choice(date_range, size=n_orders, p=day_probs)
    recent_cutoff = np.datetime64("2025-07-01")

    # Active vs pre-cutoff customer sampling weights so AtRisk customers churn after mid-2025
    # without distorting aggregate business seasonality
    tier_base_w = {"VIP": 9.5, "Regular": 3.8, "AtRisk": 3.0, "Occasional": 0.6}
    pre_weights = np.array([tier_base_w[t] for t in tiers], dtype=float)
    pre_weights /= pre_weights.sum()

    post_weights = np.array([0.0 if t == "AtRisk" else tier_base_w[t] for t in tiers], dtype=float)
    post_weights /= post_weights.sum()

    pre_mask = order_dates < recent_cutoff
    chosen_cust_idx = np.empty(n_orders, dtype=int)
    chosen_cust_idx[pre_mask] = rng.choice(n_customers, size=pre_mask.sum(), p=pre_weights)
    chosen_cust_idx[~pre_mask] = rng.choice(n_customers, size=(~pre_mask).sum(), p=post_weights)
    chosen_tiers = tiers[chosen_cust_idx]
    vip_mask = chosen_tiers == "VIP"

    # Occasional customers: cap at 1-2 orders each to maintain realistic low-frequency segment
    prod_indices = rng.choice(len(products), size=n_orders, p=cat_weights)
    prod_rows = products.iloc[prod_indices].reset_index(drop=True)

    # Quantities higher for VIP/Regular, lower for Occasional
    quantities = np.where(
        vip_mask,
        rng.integers(2, 6, size=n_orders),
        np.where(chosen_tiers == "Occasional", rng.integers(1, 3, size=n_orders), rng.integers(1, 4, size=n_orders)),
    )

    # Seasonal promotional discounts (higher in Nov-Dec)
    order_months = pd.to_datetime(order_dates).month
    base_disc = rng.choice([0.0, 0.05, 0.10, 0.15, 0.20], size=n_orders, p=[0.48, 0.22, 0.16, 0.09, 0.05])
    promo_boost = np.where(np.isin(order_months, [11, 12]), 0.05, 0.0)
    discount_rates = np.clip(base_disc + promo_boost, 0.0, 0.25)

    orders = pd.DataFrame(
        {
            "order_id": [f"ORD_{i:06d}" for i in range(1, n_orders + 1)],
            "order_date": pd.to_datetime(order_dates),
            "customer_id": customers["customer_id"].values[chosen_cust_idx],
            "product_id": prod_rows["product_id"].values,
            "category": prod_rows["category"].values,
            "quantity": quantities,
            "unit_price": prod_rows["unit_price"].values,
            "unit_cost": prod_rows["unit_cost"].values,
            "discount_rate": np.round(discount_rates, 2),
        }
    )

    orders["gross_revenue"] = (orders["quantity"] * orders["unit_price"]).round(2)
    orders["discount_amount"] = (orders["gross_revenue"] * orders["discount_rate"]).round(2)
    orders["net_revenue"] = (orders["gross_revenue"] - orders["discount_amount"]).round(2)
    orders["cogs"] = (orders["quantity"] * orders["unit_cost"]).round(2)
    ship_map = {k: v["ship"] for k, v in categories.items()}
    orders["shipping_cost"] = orders["category"].map(ship_map).round(2)
    orders["net_profit"] = (orders["net_revenue"] - orders["cogs"] - orders["shipping_cost"]).round(2)

    orders = orders.sort_values("order_date").reset_index(drop=True)
    orders["order_id"] = [f"ORD_{i:06d}" for i in range(1, len(orders) + 1)]

    customers.to_csv(os.path.join(out_dir, "dim_customers.csv"), index=False)
    products.to_csv(os.path.join(out_dir, "dim_products.csv"), index=False)
    orders.to_csv(os.path.join(out_dir, "fact_orders.csv"), index=False)
    print(f"Generated {len(orders):,} orders, {len(customers):,} customers, {len(products):,} products.")


if __name__ == "__main__":
    generate_retail_data()
