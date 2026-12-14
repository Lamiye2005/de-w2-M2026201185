import pandas as pd

ID = 2026201185
orders = pd.read_parquet("clean_orders.parquet")
raw_c = pd.read_json(f"customers_{ID}.jsonl", lines=True)
good_c = pd.read_parquet("clean_customers.parquet")

print("müştəri cədvəli: dublikatlı", len(raw_c), "| təmiz", len(good_c))

bad = orders.merge(raw_c[["customer_id", "city"]], on="customer_id", how="left")
ok = orders.merge(good_c[["customer_id", "city"]], on="customer_id", how="left")

print("merge sonrası sətir: dublikatlı", len(bad), "| təmiz", len(ok))
print("artıq (süni) sətir:", len(bad) - len(ok))
print("cəm gəlir: dublikatlı", round(bad["amount"].sum(), 2), "| təmiz", round(ok["amount"].sum(), 2))
print("gəlir fərqi:", round(bad["amount"].sum() - ok["amount"].sum(), 2))

try:
    orders.merge(raw_c, on="customer_id", how="left", validate="many_to_one")
    print("validate xəta vermədi")
except Exception as e:
    print("validate tutdu:", type(e).__name__)
