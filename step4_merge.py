import pandas as pd

orders = pd.read_parquet("clean_orders.parquet")
customers = pd.read_parquet("clean_customers.parquet")
print("orders:", len(orders), "| customers:", len(customers))

full = orders.merge(customers, on="customer_id", how="left",
                    validate="many_to_one", indicator=True)

print("merge sonrası sətir:", len(full))
assert len(full) == len(orders), "sətir sayı dəyişdi!"
print(full["_merge"].value_counts().to_string())

orphan = full["_merge"] == "left_only"
ids = full.loc[orphan, "customer_id"]
print("müştərisi tapılmayan sifariş:", orphan.sum(), "| unikal customer_id:", ids.nunique())
print("onların məbləği:", round(full.loc[orphan, "amount"].sum(), 2),
      "| ümumi məbləğ:", round(full["amount"].sum(), 2))

full["customer_found"] = ~orphan
full["city"] = full["city"].fillna("Naməlum")
full["email_missing"] = full["email_missing"].astype("boolean")
full = full.drop(columns="_merge")
full.to_parquet("merged.parquet", index=False)

log = pd.read_csv("cleaning_log.csv", encoding="utf-8-sig")
log = log[~log["addım"].str.startswith("merge:")]
new = pd.DataFrame([
    {"addım": "merge: orders + customers (left, many_to_one) [Dəqiqlik]",
     "əvvəl_sətir": len(orders), "sonra_sətir": len(full), "təsir_edən_sətir": 0,
     "səbəb": "Sətir sayı dəyişmədi, sətir çoxalması yoxdur"},
    {"addım": "merge: müştərisi tapılmayan sifarişlər saxlandı, city=Naməlum [Dəqiqlik]",
     "əvvəl_sətir": len(full), "sonra_sətir": len(full), "təsir_edən_sətir": int(orphan.sum()),
     "səbəb": f"customer_id {ids.min()}-{ids.max()} müştəri cədvəlində yoxdur; sifarişlər düzgündür, silsək gəlir azalar"},
])
pd.concat([log, new]).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
print("merged.parquet və cleaning_log.csv yeniləndi")
