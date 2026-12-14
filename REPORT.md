# Həftə 2 hesabatı: çirkli datanın təmizlənməsi

Tələbə ID: M2026201185 (generator üçün rəqəm hissəsi: 2026201185) · Qrup: M656a

## 1. Başlanğıc və son sətir sayı
| Cədvəl | Başlanğıc | Son | Atılan |
|---|---|---|---|
| orders | 61 570 | 60 458 | 1 112 |
| customers | 2 208 | 2 185 | 23 |
| merge (left) | 60 458 | 60 458 | 0 |

Tam addım-addım jurnal: cleaning_log.csv.

## 2. Atılan sətir qrupları və səbəbləri
| Qrup | Sətir | Səbəb |
|---|---|---|
| Tam eyni sifarişlər | 385 | order_id təkrarı tam eyni sətir sayı ilə üst-üstə düşür: eyni sifariş iki dəfə yüklənib |
| Boş amount | 189 | Məbləğ əsas göstəricidir, uydurma dəyər gəliri təhrif edər |
| Mənfi amount | 293 | Mənfi məbləğlər new (75) və cancelled (85) statuslarında da var, qaytarma deyil, səhvdir |
| Tarix 2027-03-15 | 127 | Hamısı eyni gündür, gələcək tarix, səhv və ya yer tutucu dəyər |
| amount > 1000 | 118 | Aşağıdakı outlier bölməsinə bax |
| Müştəri dublikatları | 23 | Merge zamanı sifarişlərin çoxalmasının qarşısını almaq üçün |

Qeyd: ilk ölçmədə (step2) boş amount 192, mənfi 294, 2027 tarixi 129 idi. Dublikatlar əvvəl silindiyi üçün bu sayların bir hissəsi dublikatlarla birlikdə getdi, ona görə cleaning_log-dakı rəqəmlər bir qədər azdır.

## 3. Outlier-lər: niyə sildim
IQR qaydası (hədd 112.94) 4 041 sətri (6.6%) outlier sayır. Məbləğlər sağa uzanan paylanmadadır, buna görə IQR normal, sadəcə yüksək sifarişləri də tutur. Paylanmada isə aydın boşluq var: median 33.12, 99-cu faiz 226.85, 99.9-cu faiz 13 900.46. 1000-dən böyük 118 sətir, 2000-dən böyük 116 sətir var (arada cəmi 2). Bu böyük dəyərlər başqa mənşəlidir, ona görə hədd olaraq 1000 seçdim və 118 sətri sildim. Saxlasaydım, bir neçə sətir bütün gəlirə təsir edərdi.

## 4. Ardıcıllıq və tamlıq düzəlişləri (silinmədən)
- status: completed / Completed → completed (15 065 sətir dəyişdi).
- city: 11 yazılış → 4 şəhər (1 315 sətir dəyişdi).
- telefon: 3 format → +994XXXXXXXXX (2 185 sətir).
- email: 100 boş, silinmədi, email_missing=True bayrağı əlavə edildi.

## 5. Birləşdirmə
Sifarişləri müştərilərlə left merge ilə, validate="many_to_one" və indicator=True ilə birləşdirdim. Sətir sayı dəyişmədi (60 458). **784 sifarişin müştərisi tapılmadı**: bunlar 30 müştəri ID-sinə (2186-2215) aiddir, müştəri cədvəlində isə ən böyük ID 2185-dir. Onları sildim yox, saxladım (city = Naməlum), çünki sifarişlər düzgündür, məbləğləri 34 761.43 AZN-dir (ümumi gəlirin təxminən 1.26%-i). Silsəm gəliri azaltmış olardım.

Müştəri cədvəlində dublikat qalsaydı: merge 639 süni sətir əlavə edərdi (61 097), gəlir 28 695.57 AZN (təxminən 1.04%) şişərdi. validate bunu MergeError ilə tutur (step7_output.txt).

## 6. Analitik nəticələr (step5_output.txt)
- (a) Şəhər x ay gəlir pivotu: 5 sətir (4 şəhər və Naməlum) x 12 ay, yalnız completed sifarişlər (30 244 sətir), cəm gəlir 1 376 056.51.
- (b) 1-ci və 2-ci sifariş arası median: **9.0 gün** (bütün sifarişlər), yalnız completed üçün 17.0 gün. Əsas rəqəm kimi 9.0 götürdüm, çünki tapşırıq (b) üçün status şərti qoymur.
- (c) Ən çox gəlir: xana kimi **Sumqayıt, 2026-02 (34 271.10)**; ay üzrə **2026-02 (120 523.66)**; şəhər üzrə **Sumqayıt (369 648.18)**.

## 7. pandas və Polars (step6_output.txt)
Eyni təmizləmə və 4(a) cədvəlini pandas ilə və Polars lazy API ilə yazdım. Nəticələr eynidir (60 xana, cəm 1 376 056.51).

| | 3 ölçmə (san) | Orta (median) |
|---|---|---|
| pandas | 0.129, 0.135, 0.136 | 0.135 |
| Polars lazy | 0.044, 0.042, 0.043 | 0.043 |

Mənim datamda Polars təxminən **3.1 dəfə** sürətli oldu. Mütləq fərq cəmi təxminən 0.09 saniyədir, çünki data kiçikdir (təxminən 61 min sətir); böyük datada fərq artır. explain() planında predicate pushdown görünür: boş, mənfi və 1000-dən böyük məbləğ filtri oxuma əməliyyatının içinə (SELECTION) keçib, status və tarix filtri isə join-dən əvvələ çəkilib. Projection pushdown isə məhdud qalıb (PROJECT */5 COLUMNS), çünki unique() bütün sütunları tələb edir. Tam plan aşağıda və polars_plan.txt faylındadır.

## 8. Maraqlı məsləhətlərdən öyrəndiklərim
- df.sample(15, random_state=1): təsadüfi 15 sətirdə heç bir problem görünmədi, deməli problemlər nadirdir və head() ilə tapılmır, saymaq lazımdır.
- lf.explain(): optimallaşdırıcının filtrləri oxumanın içinə və join-dən əvvələ özü köçürdüyünü gördüm, amma unique() səbəbindən bütün sütunlar oxundu.
- Dublikat müştəri sətirinin gəliri 28 695.57 AZN şişirdə biləcəyini öz datamda ölçdüm (bölmə 5).

## Əlavə: Polars explain() çıxışı

```
SORT BY [col("city"), col("month")]
  AGGREGATE[maintain_order: false]
    [col("amount").sum().alias("revenue")] BY [col("city"), col("month")]
    FROM
    simple π 3/3 ["city", "month", "amount"]
       WITH_COLUMNS:
       [col("city").fill_null(["Naməlum"]), col("order_date").dt.to_string().alias("month")] 
        simple π 3/3 ["order_date", "amount", "city"]
          LEFT JOIN:
          LEFT PLAN ON: [col("customer_id")]
            simple π 3/3 ["order_date", "amount", ... 1 other column]
              FILTER col("order_date").is_between([2026-01-01, 2027-01-01]) & (col("status") == "completed")
              FROM
                simple π 4/4 ["order_date", "amount", ... 2 other columns]
                   WITH_COLUMNS:
                   [col("order_date").str.strptime(["raise"]), col("status").str.strip_chars([null]).str.to_lowercase()] 
                    simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                      UNIQUE[maintain_order: false, keep_strategy: Any] BY None
                        Csv SCAN [orders_2026201185.csv]
                        PROJECT */5 COLUMNS
                        SELECTION: (col("amount").is_not_null() & ((col("amount") >= 0.0) & (col("amount") <= 1000.0)))
                        ESTIMATED ROWS: 62828
          RIGHT PLAN ON: [col("customer_id")]
            SELECT [col("customer_id"), col("city").str.strip_chars([null]).str.to_lowercase().replace([["baki", "bakı", … "lənkəran"], ["Bakı", "Bakı", … "Lənkəran"]])]
              simple π 2/2 ["customer_id", "city"]
                UNIQUE[maintain_order: false, keep_strategy: Any] BY None
                  NDJson SCAN [customers_2026201185.jsonl]
                  PROJECT */4 COLUMNS
          END LEFT JOIN
```

