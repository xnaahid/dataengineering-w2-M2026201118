import pandas as pd

m = pd.read_parquet("data/merged_clean.parquet")

# 4(a) Şəhər x Ay gəlir pivot cədvəli (yalnız completed)
comp = m[m["status"] == "completed"].copy()
comp["month"] = comp["order_date"].dt.month
pivot = comp.pivot_table(index="city", columns="month", values="amount", aggfunc="sum").round(2)

print("=== 4(a) ŞƏHƏR x AY GƏLİR PİVOT CƏDVƏLİ (COMPLETED) ===")
print(pivot.to_string())

# 4(b) Müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianası
m_sorted = m.sort_values(["customer_id", "order_date", "order_id"])
m_sorted["rank"] = m_sorted.groupby("customer_id").cumcount() + 1
first_two = (
    m_sorted[m_sorted["rank"].isin([1, 2])]
    .pivot(index="customer_id", columns="rank", values="order_date")
    .dropna()
)
days_diff = (first_two[2] - first_two[1]).dt.days
print(f"\n=== 4(b) 1-Cİ VƏ 2-Cİ SİFARİŞ ARASINDAKI GÜNLƏRİN MEDİANASI ===")
print(f"Mediana: {days_diff.median():.1f} gün (müştəri sayı: {len(days_diff)})")

# 4(c) Gəlirin ən çox olduğu ay və şəhər
month_totals = comp.groupby("month")["amount"].sum()
city_totals = comp.groupby("city")["amount"].sum()
best_month = int(month_totals.idxmax())
best_city = str(city_totals.idxmax())
best_cell = pivot.stack().idxmax()

print("\n=== 4(c) ƏN YÜKSƏK GƏLİR ===")
print(f"Ən yüksək gəlirli ay:    {best_month}-ci ay ({month_totals.max():,.2f})")
print(f"Ən yüksək gəlirli şəhər: {best_city} ({city_totals.max():,.2f})")
print(f"Ən yüksək xana (Şəhər, Ay): {best_cell} ({pivot.loc[best_cell]:,.2f})")
