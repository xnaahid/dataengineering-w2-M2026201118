import pandas as pd

SID = 2026201118
o = pd.read_parquet("data/orders_clean.parquet")
c = pd.read_parquet("data/customers_clean.parquet")

# 1. Birləşdirmə (validate + indicator)
merged = o.merge(c, on="customer_id", how="left", validate="many_to_one", indicator=True)

print("=== MERGE INDICATOR NƏTİCƏSİ ===")
print(merged["_merge"].value_counts())

unmatched_cnt = int((merged["_merge"] == "left_only").sum())
print(f"\nMüştərisi tapılmayan sifariş sayı (left_only): {unmatched_cnt}")

# Tapılmayanları silirik (şəhər üzrə gəlir analizi üçün müştəri lazımdır)
n_before = len(merged)
m_clean = merged[merged["_merge"] == "both"].drop(columns=["_merge"]).copy()
n_after = len(m_clean)
m_clean.to_parquet("data/merged_clean.parquet", index=False)

# cleaning_log.csv-yə birləşdirmə addımını əlavə et
log_df = pd.read_csv("cleaning_log.csv")
if "merge_drop_orphan_orders" not in log_df["addım"].values:
    new_row = pd.DataFrame([{
        "addım": "merge_drop_orphan_orders",
        "əvvəl_sətir": n_before,
        "sonra_sətir": n_after,
        "təsir_edən_sətir": unmatched_cnt,
        "səbəb": "Tamlıq/Düzgünlük: müştəri cədvəlində qarşılığı olmayan sifarişlər silindi",
    }])
    log_df = pd.concat([log_df, new_row], ignore_index=True)
    log_df.to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")

print(f"Son təmiz birləşmiş sətir sayı: {n_after}")

# 2. Bonus yoxlama: 1 dublikat müştəri gəlir hesabatını necə dəyişir?
raw_c = pd.read_json(f"data/customers_{SID}.jsonl", lines=True)
first_dup_id = int(raw_c[raw_c.duplicated(subset=["customer_id"])]["customer_id"].iloc[0])
c_one_dup = pd.concat([c, c[c["customer_id"] == first_dup_id]], ignore_index=True)

rev_clean = m_clean[m_clean["status"] == "completed"]["amount"].sum()
m_dup = o.merge(c_one_dup, on="customer_id", how="inner")
rev_dup = m_dup[m_dup["status"] == "completed"]["amount"].sum()

print(f"\n=== BONUS: 1 DUBLİKAT MÜŞTƏRİ TƏSİRİ (customer_id={first_dup_id}) ===")
print(f"Təmiz ümumi gəlir:        {rev_clean:,.2f}")
print(f"1 dublikatla ümumi gəlir: {rev_dup:,.2f}")
print(f"Süni artım (fərq):        +{rev_dup - rev_clean:,.2f}")
