import pandas as pd

df = pd.read_parquet("merged.parquet")
df["order_date"] = pd.to_datetime(df["order_date"])

# (a) şəhər x ay gəlir pivotu, yalnız tamamlanmış sifarişlər
done = df[df["status"] == "completed"].copy()
done["month"] = done["order_date"].dt.to_period("M").astype(str)
pivot = done.pivot_table(index="city", columns="month", values="amount",
                         aggfunc="sum", fill_value=0).round(2)
print("=== (a) şəhər x ay gəlir ===")
print(pivot.to_string())
print("completed sətir:", len(done), "| cəm gəlir:", round(done["amount"].sum(), 2))

# (b) 1-ci və 2-ci sifariş arasındakı günlərin medianı
def median_gap(d):
    d = d.sort_values(["customer_id", "order_date", "order_id"]).copy()
    d["no"] = d.groupby("customer_id").cumcount() + 1
    first = d[d["no"] == 1].set_index("customer_id")["order_date"]
    second = d[d["no"] == 2].set_index("customer_id")["order_date"]
    gap = (second - first).dropna().dt.days
    return gap.median(), len(gap)

print("=== (b) 1-ci və 2-ci sifariş arası gün (median) ===")
m, k = median_gap(df)
print("bütün sifarişlər:", m, "gün | 2+ sifarişi olan müştəri:", k)
m2, k2 = median_gap(done)
print("yalnız completed:", m2, "gün | 2+ sifarişi olan müştəri:", k2)

# (c) ən çox gəlir
print("=== (c) ən çox gəlir ===")
long = pivot.reset_index().melt(id_vars="city", var_name="month", value_name="revenue")
print("ən yüksək 3 xana (şəhər, ay):")
print(long.sort_values("revenue", ascending=False).head(3).to_string(index=False))
print("ay üzrə cəm:")
print(pivot.sum().round(2).sort_values(ascending=False).head(3).to_string())
print("şəhər üzrə cəm:")
print(pivot.sum(axis=1).round(2).sort_values(ascending=False).to_string())
