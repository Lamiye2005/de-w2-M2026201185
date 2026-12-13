import time, statistics
import pandas as pd
import polars as pl

ID = 2026201185
ORD = f"orders_{ID}.csv"
CUS = f"customers_{ID}.jsonl"
LIMIT = 1000
CITY_MAP = {"baki": "Bakı", "bakı": "Bakı", "baku": "Bakı",
            "gence": "Gəncə", "gəncə": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lankaran": "Lənkəran", "lənkəran": "Lənkəran"}

def pandas_pipeline():
    o = pd.read_csv(ORD)
    c = pd.read_json(CUS, lines=True)
    o = o.drop_duplicates().dropna(subset=["amount"])
    o = o[o["amount"] >= 0]
    o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
    o = o[(o["order_date"].dt.year == 2026) & (o["amount"] <= LIMIT)]
    o["status"] = o["status"].str.strip().str.lower()
    c = c.drop_duplicates()
    c["city"] = c["city"].str.strip().str.lower().map(CITY_MAP)
    m = o.merge(c[["customer_id", "city"]], on="customer_id", how="left", validate="many_to_one")
    m["city"] = m["city"].fillna("Naməlum")
    d = m[m["status"] == "completed"].copy()
    d["month"] = d["order_date"].dt.strftime("%Y-%m")
    out = d.groupby(["city", "month"], as_index=False)["amount"].sum()
    return out.rename(columns={"amount": "revenue"}).sort_values(["city", "month"]).reset_index(drop=True)

def polars_lazy():
    orders = (
        pl.scan_csv(ORD, null_values=["N/A"], infer_schema_length=10000)
        .unique()
        .drop_nulls("amount")
        .filter(pl.col("amount") >= 0)
        .with_columns(pl.col("order_date").str.to_date("%d.%m.%Y"),
                      pl.col("status").str.strip_chars().str.to_lowercase())
        .filter((pl.col("order_date").dt.year() == 2026) & (pl.col("amount") <= LIMIT))
    )
    customers = (
        pl.scan_ndjson(CUS)
        .unique()
        .select("customer_id",
                pl.col("city").str.strip_chars().str.to_lowercase().replace(CITY_MAP))
    )
    return (
        orders.join(customers, on="customer_id", how="left", validate="m:1")
        .with_columns(pl.col("city").fill_null("Naməlum"))
        .filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.strftime("%Y-%m").alias("month"))
        .group_by("city", "month")
        .agg(pl.col("amount").sum().alias("revenue"))
        .sort("city", "month")
    )

def bench(fn, n=3):
    times = []
    for _ in range(n):
        t = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t)
    return statistics.median(times), times

# --- nəticələrin müqayisəsi ---
pd_res = pandas_pipeline()
pl_res = polars_lazy().collect()
a = {(r.city, r.month): r.revenue for r in pd_res.itertuples()}
b = {(r["city"], r["month"]): r["revenue"] for r in pl_res.iter_rows(named=True)}
same = a.keys() == b.keys() and all(abs(a[k] - b[k]) < 0.01 for k in a)
print("=== NƏTİCƏLƏR EYNİDİR? ===", same)
print("pandas: xana", len(a), "| cəm", round(sum(a.values()), 2))
print("Polars: xana", len(b), "| cəm", round(sum(b.values()), 2))

# --- vaxt ölçməsi ---
pd_med, pd_all = bench(pandas_pipeline)
pl_med, pl_all = bench(lambda: polars_lazy().collect())
print("=== İCRA MÜDDƏTİ (3 ölçmə, saniyə) ===")
print("pandas :", [round(x, 3) for x in pd_all], "| orta (median):", round(pd_med, 3))
print("Polars :", [round(x, 3) for x in pl_all], "| orta (median):", round(pl_med, 3))
print("pandas / Polars nisbəti:", round(pd_med / pl_med, 2))

# --- sorğu planı ---
plan = polars_lazy().explain()
with open("polars_plan.txt", "w", encoding="utf-8") as f:
    f.write(plan)
print("=== explain() planı polars_plan.txt faylına yazıldı ===")

# --- Polars-da pivot (4a) ---
pl.Config.set_tbl_cols(-1)
pl.Config.set_tbl_width_chars(300)
try:
    print(pl_res.pivot(on="month", index="city", values="revenue").sort("city"))
except Exception as e:
    print("pivot xətası:", e)
