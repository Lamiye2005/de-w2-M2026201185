import pandas as pd

ID = 2026201185
OUTLIER_LIMIT = 1000   # bu həddən böyük məbləğ outlier sayılır

orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)
log = []

def add(step, before, after, reason, affected=None):
    if affected is None:
        affected = before - after
    log.append({"addım": step, "əvvəl_sətir": before, "sonra_sətir": after,
                "təsir_edən_sətir": int(affected), "səbəb": reason})
    print(f"{step}: {before} -> {after} (təsir: {int(affected)})")

# ---------------- ORDERS ----------------
n = len(orders)
orders = orders.drop_duplicates()
add("orders: tam eyni sətirlər silindi [Unikallıq]", n, len(orders),
    "Təkrar yüklənmə; sətirlər tam eynidir, biri saxlanıldı")

n = len(orders)
orders = orders.dropna(subset=["amount"])
add("orders: boş amount silindi [Tamlıq]", n, len(orders),
    "Məbləğ əsas göstəricidir, uydurma dəyər yazılmadı")

n = len(orders)
orders = orders[orders["amount"] >= 0]
add("orders: mənfi amount silindi [Düzgünlük]", n, len(orders),
    "Mənfi məbləğ new/cancelled statuslarında da var, qaytarma deyil, səhvdir")

orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d.%m.%Y")
n = len(orders)
orders = orders[orders["order_date"].dt.year == 2026]
add("orders: 2027-03-15 tarixli sətirlər silindi [Vaxtında olma]", n, len(orders),
    "Gələcək tarix, hamısı eyni gündür, səhv/yer tutucu dəyər")

n = len(orders)
orders = orders[orders["amount"] <= OUTLIER_LIMIT]
add(f"orders: amount > {OUTLIER_LIMIT} silindi [Düzgünlük/outlier]", n, len(orders),
    "Paylanmada boşluq var (99%=227, 99.9%=13900); başqa mənşəli dəyərlərdir")

old = orders["status"]
orders["status"] = orders["status"].str.strip().str.lower()
add("orders: status standartlaşdırıldı [Ardıcıllıq]", len(orders), len(orders),
    "Completed -> completed", affected=(old != orders["status"]).sum())

# ---------------- CUSTOMERS ----------------
n = len(customers)
customers = customers.drop_duplicates()
assert customers["customer_id"].is_unique
add("customers: tam eyni sətirlər silindi [Unikallıq]", n, len(customers),
    "Merge zamanı sifarişlərin çoxalmaması üçün")

city_map = {"baki": "Bakı", "bakı": "Bakı", "baku": "Bakı",
            "gence": "Gəncə", "gəncə": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lankaran": "Lənkəran", "lənkəran": "Lənkəran"}
old = customers["city"]
customers["city"] = customers["city"].str.strip().str.lower().map(city_map)
assert customers["city"].notna().all()
add("customers: city standartlaşdırıldı (11 -> 4) [Ardıcıllıq]", len(customers), len(customers),
    "Eyni şəhərin müxtəlif yazılışları birləşdirildi", affected=(old != customers["city"]).sum())

old = customers["phone"]
digits = customers["phone"].str.replace(r"\D", "", regex=True)
customers["phone"] = "+994" + digits.str[-9:]
add("customers: telefon +994XXXXXXXXX formatına salındı [Ardıcıllıq]", len(customers), len(customers),
    "3 fərqli yazılış formatı vahidləşdirildi", affected=(old != customers["phone"]).sum())

customers["email_missing"] = customers["email"].isna()
customers["email"] = customers["email"].str.strip().str.lower()
add("customers: boş email bayraqla saxlandı [Tamlıq]", len(customers), len(customers),
    "Silinmədi, email_missing=True bayrağı əlavə edildi", affected=customers["email_missing"].sum())

# ---------------- YAZ ----------------
orders.to_parquet("clean_orders.parquet", index=False)
customers.to_parquet("clean_customers.parquet", index=False)
pd.DataFrame(log).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
print("Son: orders", len(orders), "| customers", len(customers))
