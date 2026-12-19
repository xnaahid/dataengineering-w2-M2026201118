# 🤖 Süni İntellekt İstifadəsi Hesabatı

**Tələbə ID:** `M2026201118`

Bu sənəd layihənin icrası zamanı süni intellekt (Sİ) alətlərindən hansı mərhələlərdə istifadə olunduğunu və əldə edilən nəticələrin necə doğrulandığını əks etdirir.

---

## 🛠️ 1. Harada istifadə olundu?

Süni intellekt layihənin aşağıdakı texniki və struktur hissələrində köməkçi vasitə kimi tətbiq edildi:

- **Arxitektura və struktur:** Layihə qovluq strukturunun optimal şəkildə qurulması.
- **Kod yazımı:** `pandas` və `Polars Lazy API` əsasında məlumatların təmizlənməsi (cleaning) və müqayisəsi skriptlərinin hazırlanması.
- **Sənədləşmə:** Yekun hesabat şablonlarının tərtib edilməsi.

---

## ✅ 2. Necə yoxlanıldı və doğrulandı?

Sİ tərəfindən yaradılan bütün kod və şablonlar kor-koranə qəbul edilməmiş, fərdi şəkildə test edilərək təsdiqlənmişdir:

- **Test mühiti:** Skriptlər `2026201118` tələbə ID-si ilə yaradılmış fərdi dataset üzərində **Windows PowerShell** mühitində icra olundu.
- **Struktur yoxlanışı:** Hər bir emal addımındakı sətir sayları, `validate` və `indicator` çıxışları nəzarətdən keçirildi.
- **Dəqiqlik təsdiqi:** `pandas` və `Polars` kitabxanalarından alınan nəticələrin tam eyni olduğu (`0.000000` fərq) təsdiqləndi.
- **Performans və sübut:** İcra vaxtları müqayisə edildi (`pandas`: **0.1398s** vs `Polars`: **0.0276s**) və bütün mərhələlər ekran görüntüləri (screenshot) ilə sənədləşdirildi.
