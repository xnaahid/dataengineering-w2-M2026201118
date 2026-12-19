# Həftə 2 Hesabatı — Çirkli Datanın Təmizlənməsi

- **Tələbə:** Nahid  
- **Tələbə ID:** M2026201118 (Generator ID: `2026201118`)  
- **Qrup:** M656a  

## 1. İlkin tanımada görünən 3 şübhəli məqam
1. **Status registr uyğunsuzluğu:** `orders` cədvəlində tamamlanmış sifarişlər iki fərqli formada yazılıb — `completed` (15,529) və `Completed` (15,213).
2. **Şəhər adlarının qeyri-standart yazılışı:** `customers` cədvəlində eyni şəhər fərqli registr, əlifba və boşluqlarla verilib (məs. `Bakı`, `BAKU`, `baki`, ` Bakı `; `Gəncə`, `Gence`, `GANJA`).
3. **Anomal məbləğlər və gələcək tarix:** `orders` cədvəlində `N/A` məbləğlər (193), mənfi məbləğlər, `93,830.00`-a çatan ekstremal dəyərlər və `15.03.2027` tarixli gələcək qeydlər aşkarlandı.

## 2. Başlanğıc / son sətir sayları və altı keyfiyyət ölçüsü
- **Başlanğıc sətir sayı:** `orders_2026201118.csv` = **61,445** | `customers_2026201118.jsonl` = **2,140**
- **Təmizləmədən sonra:** `orders` = **60,372** | `customers` = **2,118**
- **Birləşdirmədən sonra son sətir sayı:** **59,498** (ümumilikdə **1,947** sifariş sətri silindi)

| Keyfiyyət ölçüsü | Tapılan problem | Təsir edən sətir | Tətbiq edilən əməliyyat |
|---|---|---|---|
| **Unikallıq** | Tam dublikat sifarişlər (327) və dublikat `customer_id`-lər (22) | 349 | Silindi |
| **Tamlıq** | Boş `amount` (`N/A`: 192), müştərisi tapılmayan sifarişlər (874), boş `email` (73) | 1,139 | `amount` və orphan sifarişlər silindi; `email` saxlanıldı |
| **Düzgünlük** | Mənfi və ya sıfır məbləğlər (`amount <= 0`) | 292 | Silindi |
| **Vaxtında olma** | 2027-ci ilə aid gələcək tarix (`15.03.2027`) | 138 | Silindi |
| **Dəqiqlik** | Ekstremal outlier-lər (`amount > 1000`, 500x xətası) | 124 | Silindi |
| **Ardıcıllıq** | `status` registr fərqi (14,971) və şəhər adları (1,282) | 16,253 | Standart formata gətirildi |

## 3. Outlier-lərin silinməsinin əsası
Datanın paylanmasında normal sifarişlər `930.28` məbləğinə qədər uzanır, növbəti ən kiçik dəyər isə birdən-birə `3,105.00`-dan başlayıb `93,830.00`-a qədər yüksəlir. Bu kəskin qırılma (930.28 → 3,105.00) 124 sətirin real alış-veriş deyil, texniki (500x) vurma xətası olduğunu sübut edir. Bu səbəbdən `amount > 1000` qaydası ilə silindi.

## 4. Birləşdirmə və Analitik Nəticələr
- **Müştərisi tapılmayan sifarişlər (`left_only`):** **874** sətir silindi (`both` = 59,498, `right_only` = 0).
- **1-ci və 2-ci sifariş arasındakı günlərin medianası:** **9.0 gün** (2,118 müştəri üzrə).
- **Ən yüksək gəlirli ay:** **12-ci ay** (`116,862.19`).
- **Ən yüksək gəlirli şəhər:** **Lənkəran** (`347,830.72`).
- **Ən yüksək (Şəhər × Ay) xanası:** **Lənkəran, 12-ci ay** (`32,452.14`).

### Şəhər × Ay Gəlir Pivot Cədvəli (yalnız `completed`)

| Şəhər | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Bakı** | 26465.81 | 27048.41 | 26514.01 | 26398.38 | 26779.37 | 28340.27 | 25785.55 | 27002.87 | 25377.23 | 26782.71 | 26020.44 | 27262.94 |
| **Gəncə** | 26987.84 | 28314.27 | 27518.50 | 27738.71 | 26721.11 | 28139.24 | 26377.17 | 28908.16 | 30677.58 | 31916.27 | 31927.42 | 28521.77 |
| **Lənkəran** | 27766.46 | 29087.44 | 28843.62 | 27558.22 | 28339.73 | 28180.92 | 31017.89 | 29925.92 | 29073.69 | 28182.00 | 27402.69 | 32452.14 |
| **Sumqayıt** | 28675.00 | 32148.50 | 28446.00 | 27849.42 | 29016.22 | 26393.56 | 27201.15 | 29901.19 | 29458.52 | 28862.01 | 27345.60 | 28625.34 |

## 5. pandas vs Polars Lazy API Müqayisəsi
- **Nəticə eyniliyi:** Maksimum mütləq fərq `0.000000` (100% eyni).
- **pandas orta icra müddəti (3 ölçmə):** `0.1398` saniyə
- **Polars Lazy API orta icra müddəti (3 ölçmə):** `0.0276` saniyə
- **Sürət fərqi:** Polars bu datada pandas-dan **5.07x daha sürətlidir**.

### Polars Optimallaşdırılmış Plan (`lf.explain(optimized=True)`)
```text
AGGREGATE[maintain_order: false]
  [col("amount").sum().round().alias("revenue")] BY [col("city"), col("month")]
  FROM
  simple π 3/3 ["city", "month", "amount"]
    INNER JOIN:
    LEFT PLAN ON: [col("customer_id")]
      simple π 3/3 ["amount", "month", ... 1 other column]
         WITH_COLUMNS:
         [col("order_date").dt.month().alias("month")] 
          simple π 3/3 ["customer_id", "order_date", ... 1 other column]
            FILTER (col("order_date") <= 2026-12-31) & (col("status") == "completed")
            FROM
              simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                 WITH_COLUMNS:
                 [col("order_date").str.strptime(["raise"]), col("status").str.strip_chars([null]).str.to_lowercase()] 
                  simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                    UNIQUE[maintain_order: false, keep_strategy: Any] BY None
                      Csv SCAN [data/orders_2026201118.csv]
                      PROJECT */5 COLUMNS
                      SELECTION: (col("amount").is_not_null() & ((col("amount") > 0.0) & (col("amount") <= 1000.0)))
                      ESTIMATED ROWS: 64477
    RIGHT PLAN ON: [col("customer_id")]
      simple π 2/2 ["city", "customer_id"]
         WITH_COLUMNS:
         [col("city").str.strip_chars().str.to_lowercase().replace_strict([["bakı", "baku", … "lankaran"], ["Bakı", "Bakı", … "Lənkəran"]])] 
          UNIQUE[maintain_order: false, keep_strategy: Any] BY Some(["customer_id"])
            NDJson SCAN [data/customers_2026201118.jsonl]
            PROJECT 2/4 COLUMNS
    END INNER JOIN
