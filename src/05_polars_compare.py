import time
import pandas as pd
import polars as pl

SID = 2026201118
ORDERS_PATH = f"data/orders_{SID}.csv"
CUSTOMERS_PATH = f"data/customers_{SID}.jsonl"

CITY_MAP = {
    "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}

def run_pandas():
    o = pd.read_csv(ORDERS_PATH, na_values=["N/A"])
    c = pd.read_json(CUSTOMERS_PATH, lines=True)

    o = o.drop_duplicates()
    o = o.dropna(subset=["amount"])
    o = o[o["amount"] > 0]
    o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
    o = o[o["order_date"] <= pd.Timestamp("2026-12-31")]
    o = o[o["amount"] <= 1000]
    o["status"] = o["status"].str.strip().str.lower()

    c = c.drop_duplicates(subset=["customer_id"])
    c["city"] = c["city"].str.strip().str.lower().map(CITY_MAP)

    m = o.merge(c, on="customer_id", how="inner", validate="many_to_one")
    comp = m[m["status"] == "completed"].copy()
    comp["month"] = comp["order_date"].dt.month
    return comp.pivot_table(index="city", columns="month", values="amount", aggfunc="sum").round(2).sort_index()

def build_polars_lf():
    o_lf = (
        pl.scan_csv(ORDERS_PATH, null_values=["N/A"])
        .unique()
        .drop_nulls(subset=["amount"])
        .filter(pl.col("amount") > 0)
        .with_columns(
            pl.col("order_date").str.to_date("%d.%m.%Y"),
            pl.col("status").str.strip_chars().str.to_lowercase(),
        )
        .filter(pl.col("order_date") <= pl.date(2026, 12, 31))
        .filter(pl.col("amount") <= 1000)
        .filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.month().alias("month"))
    )
    c_lf = (
        pl.scan_ndjson(CUSTOMERS_PATH)
        .unique(subset=["customer_id"])
        .with_columns(
            pl.col("city").str.strip_chars().str.to_lowercase().replace_strict(CITY_MAP).alias("city")
        )
    )
    return (
        o_lf.join(c_lf, on="customer_id", how="inner")
        .group_by(["city", "month"])
        .agg(pl.col("amount").sum().round(2).alias("revenue"))
    )

def run_polars():
    df_agg = build_polars_lf().collect()
    piv = df_agg.pivot(on="month", index="city", values="revenue").sort("city")
    return piv.select(["city"] + [str(m) for m in range(1, 13)])

# 3 ölçmənin ortası
pd_times = []
for _ in range(3):
    t0 = time.perf_counter()
    pd_piv = run_pandas()
    pd_times.append(time.perf_counter() - t0)

pl_times = []
for _ in range(3):
    t0 = time.perf_counter()
    pl_piv = run_polars()
    pl_times.append(time.perf_counter() - t0)

# Eynilik yoxlaması
pl_as_pd = pl_piv.to_pandas().set_index("city")
pl_as_pd.columns = [int(c) for c in pl_as_pd.columns]
max_diff = float((pd_piv - pl_as_pd).abs().max().max())

pd_avg = sum(pd_times) / 3
pl_avg = sum(pl_times) / 3

print(f"Maksimum fərq (pandas vs Polars): {max_diff:.6f}")
assert max_diff == 0.0, "Nəticələr üst-üstə düşmür!"
print("Nəticələr 100% EYNİDİR!\n")

print(f"pandas orta müddət (3 ölçmə): {pd_avg:.4f} san")
print(f"Polars orta müddət (3 ölçmə): {pl_avg:.4f} san")
print(f"Nisbət (pandas / Polars):     {pd_avg / pl_avg:.2f}x\n")

print("=== POLARS EXPLAIN (OPTIMIZED=TRUE) ===")
print(build_polars_lf().explain(optimized=True))
