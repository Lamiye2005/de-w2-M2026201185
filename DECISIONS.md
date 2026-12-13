# Qərar jurnalı (ID 2026201185)

## 1. Orders dublikatları silindi (385 sətir)
- **Qərar:** 61 570 → 61 185, hər dublikatdan biri saxlanıldı.
- **Rədd edilən alternativ:** saxlamaq.
- **Səbəb:** order_id təkrarı (385) tam eyni sətir sayı (385) ilə üst-üstə düşür, yəni eyni sifariş iki dəfə yüklənib. Saxlasaq gəlir süni şəkildə şişər.

## 2. Boş amount olan sətirlər silindi (189 sətir)
- **Qərar:** 61 185 → 60 996.
- **Rədd edilən alternativ:** medianla doldurmaq.
- **Səbəb:** məbləğ əsas göstəricidir, uydurma dəyər gəliri təhrif edər. Boşluq cəmi təxminən 0.3%-dir, silmək analizə təsir etmir.

## 3. Mənfi amount olan sətirlər silindi (293 sətir)
- **Qərar:** 60 996 → 60 703.
- **Rədd edilən alternativ:** abs() ilə müsbətə çevirmək.
- **Səbəb:** mənfi məbləğlər yalnız qaytarma ola bilərdi, amma onlar new (75) və cancelled (85) statuslarında da var, yəni qaytarma deyil. İşarənin yeganə səhv olduğunu sübut edə bilmədiyimiz üçün düzəltmədik.

## 4. Tarixi 2027-03-15 olan sətirlər silindi (127 sətir)
- **Qərar:** 60 703 → 60 576.
- **Rədd edilən alternativ:** tarixi boş qoyub sətri saxlamaq.
- **Səbəb:** bütün şübhəli sətirlər eyni gündür, real tarix yox, səhv və ya yer tutucudur. Ay üzrə cədvəl və sifarişlər arası gün hesablaması tarixsiz işləmir.

## 5. amount > 1000 olan sətirlər çıxarıldı (118 sətir)
- **Qərar:** 60 576 → 60 458. Hədd 1000.
- **Rədd edilən alternativ:** IQR qaydası (hədd 112.94).
- **Səbəb:** IQR 4 041 sətri (6.6%) outlier sayır, çünki məbləğlər sağa uzanan paylanmadadır. Paylanmada aydın boşluq var: 99-cu faiz 226.85, 99.9-cu faiz 13 900.46, 1000-dən böyük 118, 2000-dən böyük 116 sətir (arada cəmi 2). Böyük dəyərlər başqa mənşəlidir.

## 6. Customers dublikatları silindi və dəyərlər standartlaşdırıldı
- **Qərar:** 2 208 → 2 185 (23 dublikat); city 11 → 4 yazılış; telefon +994XXXXXXXXX formatına.
- **Rədd edilən alternativ:** dublikatları saxlayıb merge-də validate-ni söndürmək.
- **Səbəb:** müştəri cədvəlində dublikat qalsa, merge sifarişləri çoxaldar. validate="many_to_one" bunu tutur, ona görə əvvəl dublikatları silirik.

## 7. Müştərisi tapılmayan sifarişlər saxlandı (784 sətir)
- **Qərar:** left merge, city = "Naməlum", customer_found = False. Sətir sayı 60 458 → 60 458.
- **Rədd edilən alternativ:** bu sətirləri silmək.
- **Səbəb:** 784 sifariş 30 müştəri ID-sinə (2186-2215) aiddir, müştəri cədvəlində ən böyük ID 2185-dir. Sifarişlərin özü düzgündür, məbləğləri ümumi gəlirin təxminən 1.26%-ni (34 761.43 / 2 749 193.83) təşkil edir. Silsək gəliri azaltmış olardıq.

## 8. Analitik cədvəllərdə seçimlər
- **Qərar:** 1-ci və 2-ci sifariş arasındakı median bütün təmizlənmiş sifarişlər üzrə hesablandı (9.0 gün); yalnız completed variantı (17.0 gün) müqayisə üçün çap edildi. Şəhər x ay cədvəlində "Naməlum" sətri saxlanıldı.
- **Rədd edilən alternativ:** medianı yalnız completed sifarişlərlə hesablamaq; "Naməlum" sətrini cədvəldən çıxarmaq.
- **Səbəb:** tapşırıq (a)-da "yalnız tamamlanmış" deyir, (b)-də status şərti qoymur. completed götürəndə sifarişlərin təxminən yarısı düşür, "ilk" və "ikinci" sifariş zamanca aralanır və median 9-dan 17-yə qalxır. "Naməlum" 18 140.24 gəlir verir, çıxarsaq ümumi gəlir azalar.
