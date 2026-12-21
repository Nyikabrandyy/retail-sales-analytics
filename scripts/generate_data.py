import numpy as np
import pandas as pd

rng = np.random.default_rng(42)          # fixed seed = same data every run

# ---- 1. Products: name, category, price, cost ----
products = pd.DataFrame({
    "product_id":   range(1, 13),
    "product_name": ["Maize Flour 2kg", "Cooking Oil 3L", "Smartphone", "LED TV 32in",
                     "Bluetooth Speaker", "Blender", "Electric Kettle", "Sneakers",
                     "Denim Jeans", "Body Lotion", "Shampoo", "Backpack"],
    "category":     ["Groceries", "Groceries", "Electronics", "Electronics",
                     "Electronics", "Home & Kitchen", "Home & Kitchen", "Fashion",
                     "Fashion", "Health & Beauty", "Health & Beauty", "Stationery"],
    "unit_price":   [190, 780, 18500, 17500, 3200, 5200, 2300, 4500, 2600, 520, 480, 1900],
})
margin = {"Groceries": .12, "Electronics": .15, "Home & Kitchen": .30,
          "Fashion": .42, "Health & Beauty": .38, "Stationery": .33}
products["unit_cost"] = products.unit_price * (1 - products.category.map(margin))

# ---- 2. Customers ----
n_cust = 1000
customers = pd.DataFrame({
    "customer_id": np.arange(5001, 5001 + n_cust),
    "region": rng.choice(["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"],
                         n_cust, p=[.45, .2, .12, .13, .10]),
})

# ---- 3. Orders: ~25,000 order lines over 2 years ----
n = 25000
dates = pd.date_range("2025-01-01", "2026-11-30")
month_weight = pd.Series(dates.month).map({11: 1.3, 12: 1.5, 1: 1.15}).fillna(1.0).to_numpy()   # festive season peak
orders = pd.DataFrame({
    "order_id":     np.arange(100001, 100001 + n),
    "order_date":   rng.choice(dates, n, p=month_weight / month_weight.sum()),
    "customer_id":  rng.choice(customers.customer_id, n),
    "product_id":   rng.choice(products.product_id, n),
    "quantity":     rng.choice([1, 2, 3, 4], n, p=[.6, .25, .1, .05]),
    "discount_pct": rng.choice([0, .05, .10, .15], n, p=[.65, .15, .15, .05]),
    "channel":      rng.choice(["In-Store", "Online", "Mobile App"], n, p=[.55, .28, .17]),
})

# ---- 4. Inject mess so we have something to clean ----
orders = pd.concat([orders, orders.sample(100, random_state=1)])            # 100 duplicates
orders.loc[orders.sample(300, random_state=2).index, "channel"] = "online "  # bad text
orders.loc[orders.sample(20, random_state=3).index, "quantity"] = -1         # invalid qty

orders.sort_values("order_date").to_csv("data/orders_raw.csv", index=False)
customers.to_csv("data/customers.csv", index=False)
products.to_csv("data/products.csv", index=False)
print(len(orders), "order lines written")