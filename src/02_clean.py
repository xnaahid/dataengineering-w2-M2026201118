import unicodedata
import pandas as pd

SID = 2026201118
ORDERS_PATH = f"data/orders_{SID}.csv"
CUSTOMERS_PATH = f"data/customers_{SID}.jsonl"

CITY_MAP = {
    "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}

def normalize_text(s: str) -> str:
    return unicodedata.normalize("NFC", str(s)).strip().lower()

log = []

def add_log(step, before, after, affected, reason):
    log.append({
        "addım": step,
        "əvvəl_sətir": before,
        "sonra_sətir": after,
        "təsir_edən_sətir": affected,
        "səbəb": reason,
    })

# --- 1. ORDERS TƏMİZLƏMƏ ---
o = pd.read_csv(ORDERS_PATH, na_values=["N/A"])

# 1.1 Unikallıq: tam dublikat sətirlər
n0 = len(o)
o = o.drop_duplicates().copy()
n1 = len(o)
add_log("orders_drop_duplicates", n0, n1, n0 - n1, "Unikallıq: tam dublikat sifariş sətirləri silindi")

# 1.2 Tamlıq: boş (N/A) məbləğlər
o = o.dropna(subset=["amount"]).copy()
n2 = len(o)
add_log("orders_drop_na_amount", n1, n2, n1 - n2, "Tamlıq: məbləği N/A olan sifarişlər silindi")

# 1.3 Düzgünlük: mənfi və ya sıfır məbləğlər
o = o[o["amount"] > 0].copy()
n3 = len(o)
add_log("orders_drop_nonpositive_amount", n2, n3, n2 - n3, "Düzgünlük: mənfi və sıfır məbləğlər silindi")

# 1.4 Vaxtında olma / Düzgünlük: gələcək tarixlər (2027)
o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
o = o[o["order_date"] <= pd.Timestamp("2026-12-31")].copy()
n4 = len(o)
add_log("orders_drop_future_dates", n3, n4, n3 - n4, "Vaxtında olma: 2027-ci ilə aid gələcək tarixli sətirlər silindi")

# 1.5 Dəqiqlik: ekstremal outlier-lər (amount > 1000; xam datada *500 xətası)
o = o[o["amount"] <= 1000].copy()
n5 = len(o)
add_log("orders_drop_outliers", n4, n5, n4 - n5, "Dəqiqlik: 1000-dən böyük anomaliya (500x) məbləğlər silindi")

# 1.6 Ardıcıllıq: status sütununun standartlaşdırılması
status_norm = o["status"].map(normalize_text)
status_changed = int((o["status"] != status_norm).sum())
o["status"] = status_norm
add_log("orders_normalize_status", n5, n5, status_changed, "Ardıcıllıq: 'Completed' -> 'completed' vahid formata gətirildi")

# --- 2. CUSTOMERS TƏMİZLƏMƏ ---
c = pd.read_json(CUSTOMERS_PATH, lines=True)

# 2.1 Unikallıq: dublikat müştərilər
cn0 = len(c)
c = c.drop_duplicates(subset=["customer_id"]).copy()
cn1 = len(c)
add_log("customers_drop_duplicates", cn0, cn1, cn0 - cn1, "Unikallıq: təkrarlanan customer_id sətirləri silindi")

# 2.2 Ardıcıllıq: şəhər adlarının standartlaşdırılması
city_clean = c["city"].map(normalize_text).map(CITY_MAP)
city_changed = int((c["city"] != city_clean).sum())
c["city"] = city_clean
add_log("customers_normalize_city", cn1, cn1, city_changed, "Ardıcıllıq: şəhər adları 4 standart formata gətirildi")

# 2.3 Tamlıq (yoxlama): email boşluqları saxlanılır
na_email = int(c["email"].isna().sum())
add_log("customers_keep_null_email", cn1, cn1, na_email, "Tamlıq: boş email gəlir analizinə mane olmadığı üçün sətirlər saxlanıldı")

# Nəticələri yadda saxla
log_df = pd.DataFrame(log)
log_df.to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
o.to_parquet("data/orders_clean.parquet", index=False)
c.to_parquet("data/customers_clean.parquet", index=False)

print("=== CLEANING LOG ===")
print(log_df.to_string(index=False))
