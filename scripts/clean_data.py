import pandas as pd

orders = pd.read_csv("data/orders_raw.csv", parse_dates=["order_date"])
customers = pd.read_csv("data/customers.csv")
products = pd.read_csv("data/products.csv")

# ---------------- AUDIT: look before you fix ----------------
raw_rows = len(orders)
print("=== AUDIT (before cleaning) ===")
print("rows:                ", raw_rows)
print("exact duplicate rows:", orders.duplicated().sum())
print("quantity <= 0:       ", (orders.quantity <= 0).sum())
print("channel spellings:   ", orders.channel.unique())

# ---------------- CLEAN ----------------
# 1. Remove exact duplicate rows
orders = orders.drop_duplicates()
after_dups = len(orders)

# 2. Standardise text: "online " -> "Online"
orders["channel"] = orders["channel"].str.strip().str.title()

# 3. Remove impossible quantities
orders = orders[orders.quantity > 0]

# ---------------- ENRICH ----------------
# Attach product and customer details to each order line
fact = (orders
        .merge(products, on="product_id", how="left")
        .merge(customers, on="customer_id", how="left"))

# Money columns
fact["gross_sales"]  = fact.quantity * fact.unit_price
fact["discount_kes"] = fact.gross_sales * fact.discount_pct
fact["revenue"]      = fact.gross_sales - fact.discount_kes
fact["cogs"]         = fact.quantity * fact.unit_cost
fact["profit"]       = fact.revenue - fact.cogs

# ---------------- CHECKS ----------------
assert fact.isna().sum().sum() == 0, "missing values after merge!"
print("\n=== AFTER CLEANING ===")
print("duplicates removed:     ", raw_rows - after_dups)
print("bad quantities removed: ", after_dups - len(fact))
print("clean rows:             ", len(fact))
print("channel spellings:      ", fact.channel.unique())
print(f"Total revenue: KES {fact.revenue.sum():,.0f}")
print(f"Total profit:  KES {fact.profit.sum():,.0f}")
print(f"Gross margin:  {fact.profit.sum() / fact.revenue.sum():.1%}")

fact.to_csv("data/fact_sales.csv", index=False)
print("\nsaved data/fact_sales.csv")