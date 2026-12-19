# Qərar Jurnalı — M2026201118

Bu sənəd `orders_2026201118.csv` (61,445 sətir) və `customers_2026201118.jsonl` (2,140 sətir) fayllarının təmizlənməsi zamanı verilmiş əsas data mühəndisliyi qərarlarını, rədd edilən alternativləri və onların əsaslarını əks etdirir.

## Qərar 1: Məbləği boş (`N/A`) olan sifarişlər (192 sətir)
- **Seçilən qərar:** Sətirləri silmək (`dropna(subset=["amount"])`).
- **Rədd edilən alternativ:** Mediana (`33.27`) və ya orta məbləğlə doldurmaq (imputation).
- **Səbəb:** Gəlir hesabatında məbləği süni rəqəmlə doldurmaq maliyyə dəqiqliyini pozur. 192 sətir ümumi sifarişlərin cəmi 0.31%-ni təşkil etdiyindən silinməsi analitik nəticələri təhrif etmir.

## Qərar 2: Mənfi və sıfır məbləğli sifarişlər (292 sətir)
- **Seçilən qərar:** `amount <= 0` olan sətirləri silmək.
- **Rədd edilən alternativ:** `abs(amount)` tətbiq edərək müsbətə çevirmək.
- **Səbəb:** Mənfi məbləğin geri qaytarma (refund), yoxsa daxiletmə xətası olduğu bilinmir. Mütləq qiymətə çevirmək ümumi gəliri əsassız şişirdə bilər.

## Qərar 3: Ekstremal outlier-lər (`amount > 1000`, 124 sətir)
- **Seçilən qərar:** `amount > 1000` olan 124 sətri silmək.
- **Rədd edilən alternativ:** Olduğu kimi saxlamaq və ya yuxarı həddə (winsorization / p99) sıxmaq.
- **Səbəb:** Normal sifarişlərin maksimumu `930.28`, anomaliyaların minimumu isə `3,105.00` (maksimum `93,830.00`) təşkil edir. Aradakı kəskin boşluq bu 124 sətirin 500x vurma xətası olduğunu göstərir; onları saxlamaq şəhər və ay üzrə gəlir müqayisəsini tamamilə pozardı.

## Qərar 4: Gələcək tarixli sifarişlər (`15.03.2027`, 138 sətir)
- **Seçilən qərar:** `order_date > 2026-12-31` olan 138 sətri silmək.
- **Rədd edilən alternativ:** Tarixi 2026-cı ilə dəyişib saxlamaq.
- **Səbəb:** Datanın əhatə etdiyi dövr 2026-cı ildir. Gələcək tarixli qeydlərin əslində hansı aya aid olduğunu bilmək mümkün deyil, ona görə də təxmini tarix yazmaq əvəzinə silindi.

## Qərar 5: Müştərisi tapılmayan sifarişlər (`left_only`, 874 sətir)
- **Seçilən qərar:** Birləşdirmədən sonra yalnız hər iki cədvəldə olanları (`_merge == "both"`) saxlamaq.
- **Rədd edilən alternativ:** Şəhər sütununa `"Naməlum"` yazıb saxlamaq.
- **Səbəb:** Mövcud olmayan `customer_id`-lər (2119–2148) referential integrity pozuntusudur və 4 real şəhər üzrə gəlir pivot cədvəlinə aid deyil.

## Qərar 6: Müştəri cədvəlində boş `email` sahəsi (73 sətir)
- **Seçilən qərar:** Sətirləri silmədən saxlamaq.
- **Rədd edilən alternativ:** E-poçtu boş olan müştəriləri silmək.
- **Səbəb:** `email` sütunu şəhər/ay gəlir analizinə və sifariş intervallarına təsir etmir. Bu 73 müştərini silmək onların yüzlərlə real sifarişinin itirilməsinə səbəb olardı.
