import pandas as pd

ID = 2026201185
orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)

for name, df in [("ORDERS", orders), ("CUSTOMERS", customers)]:
    print("=" * 20, name, "=" * 20)
    print("shape:", df.shape)
    print(df.head())
    df.info()
    print(df.isna().sum())

print(orders["status"].value_counts(dropna=False))
print(customers["city"].value_counts(dropna=False))
print(orders.sample(15, random_state=1))