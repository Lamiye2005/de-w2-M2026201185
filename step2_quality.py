import pandas as pd

ID = 2026201185
orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)
dates = pd.to_datetime(orders["order_date"], format="%d.%m.%Y", errors="coerce")

print("=== 1. TAMLIQ ===")
print("amount boş:", orders["amount"].isna().sum())
print("email boş:", customers["email"].isna().sum())

print("=== 2. UNİKALLIQ ===")
print("orders tam eyni sətir:", orders.duplicated().sum())
print("orders order_id təkrarı:", orders["order_id"].duplicated().sum())
print("customers tam eyni sətir:", customers.duplicated().sum())
print("customers customer_id təkrarı:", customers["customer_id"].duplicated().sum())

print("=== 3. DÜZGÜNLÜK ===")
print("mənfi məbləğ:", (orders["amount"] < 0).sum())
print("tarixi çevrilməyən:", dates.isna().sum())
print("2026-dan kənar tarix:", (dates.dt.year != 2026).sum())
q1, q3 = orders["amount"].quantile([0.25, 0.75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print("IQR sərhədləri:", round(low, 2), round(high, 2))
print("IQR outlier sayı:", ((orders["amount"] < low) | (orders["amount"] > high)).sum())
print("ən böyük 10 məbləğ:")
print(orders["amount"].nlargest(10).to_string())

print("=== 4. ARDICILLIQ ===")
print("status yazılışı:", orders["status"].nunique(), "-> kiçik hərflə:", orders["status"].str.lower().nunique())
print("city yazılışı:", customers["city"].nunique())
digits = customers["phone"].str.replace(r"\D", "", regex=True)
print("telefon rəqəm uzunluğu:")
print(digits.str.len().value_counts().to_string())

print("=== 5. VAXTINDA OLMA ===")
print("tarix aralığı:", dates.min().date(), "-", dates.max().date())

print("=== 6. DƏQİQLİK ===")
orphan = ~orders["customer_id"].isin(customers["customer_id"])
print("müştərisi tapılmayan sifariş:", orphan.sum())
