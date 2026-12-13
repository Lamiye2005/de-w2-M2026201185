import pandas as pd

ID = 2026201185
orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)
dates = pd.to_datetime(orders["order_date"], format="%d.%m.%Y")

pos = orders["amount"][orders["amount"] > 0]
print("=== müsbət məbləğlərin paylanması ===")
print(pos.quantile([0.5, 0.9, 0.99, 0.999]).round(2).to_string())
for t in [500, 1000, 2000, 5000, 10000]:
    print("məbləğ >", t, ":", (pos > t).sum())

print("=== mənfi məbləğlərin statusu ===")
neg = orders["amount"] < 0
print(orders.loc[neg, "status"].str.lower().value_counts().to_string())

print("=== 2026-dan kənar tarixlər ===")
print(dates[dates.dt.year != 2026].dt.date.value_counts().to_string())

print("=== tapılmayan müştərilər ===")
orph = orders.loc[~orders["customer_id"].isin(customers["customer_id"]), "customer_id"]
print("ID aralığı:", orph.min(), "-", orph.max(), "| unikal ID:", orph.nunique())
print("customers-də ən böyük ID:", customers["customer_id"].max())
