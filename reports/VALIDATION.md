# Veri doğrulama raporu

Kaynak `merged_femicide_df_fixed_turkish.csv`. 5757 kayıt, 17 yıl, 81 il. Haritada 5456, il bilgisi eksik 301. Yıllık ortalama 338,65.

## Kaynaklar arası kontroller

- Birleşik tabloda eksik veya bozuk tarih yok. Noktalı harf normalizasyonuyla eşleşen satırlar {'İzmir': 1}. Eşleşmeyen bilinen il yok.
- Birebir yinelenen fazla satır 0. Ad, soyad, yaş, il ve tarih anahtarında tekrar 0. Aynı normalleştirilmiş ad ve soyad (her biri en az üç karakter), aynı bilinen il ve en çok iki gün farkla 6 aday çift. Bu tarama kesin kimlik tespiti sağlamaz. Satır silinmedi.
- Özgün eşleştirme günlüğünde 1582 kaynak çifti var. İki dolu il alanı farklı olan 39, iki sayısal yaş farklı olan 38, tarihleri farklı olan 572 çift var. Farklılıklar tek başına hatalı eşleşme kanıtı değildir.
- Eski il tablosu 2008–2023 döneminde. Normalleştirme sonrası bu yıllarda farklı il-yıl hücresi sayısı 0.
- İngilizce CSV ile tarih ve il sıralaması uyumlu. İngilizce No iken açık Yok olmayan kayıt sayısı 297.
- Geçersiz −1 yaş sayısı 1. Sayısal sıfır geçerli yaş kabul edildi. Yaş bilgisi belirsiz 572.
- TÜİK ham CSV ile temiz serinin ortak analiz dönemindeki tüm nüfusları karşılaştırıldı. 1312 il/ülke-yıl girdisi. Her yıl il toplamı ülke nüfusuyla eşit.

## Yıllık denge

| Yıl | Türkiye | Haritada | İl bilinmiyor | Toplam nüfus |
|---|---:|---:|---:|---:|
| 2008 | 68 | 68 | 0 | 71517100 |
| 2009 | 120 | 119 | 1 | 72561312 |
| 2010 | 325 | 321 | 4 | 73722988 |
| 2011 | 268 | 261 | 7 | 74724269 |
| 2012 | 245 | 186 | 59 | 75627384 |
| 2013 | 302 | 211 | 91 | 76667864 |
| 2014 | 347 | 259 | 88 | 77695904 |
| 2015 | 350 | 299 | 51 | 78741053 |
| 2016 | 360 | 360 | 0 | 79814871 |
| 2017 | 413 | 413 | 0 | 80810525 |
| 2018 | 440 | 440 | 0 | 82003882 |
| 2019 | 468 | 468 | 0 | 83154997 |
| 2020 | 401 | 401 | 0 | 83614362 |
| 2021 | 423 | 423 | 0 | 84680273 |
| 2022 | 398 | 398 | 0 | 85279553 |
| 2023 | 410 | 410 | 0 | 85372377 |
| 2024 | 419 | 419 | 0 | — |

## Açıklama denetimi

Her dağılımın yayımlanan satırlarında ve yıllar genelinden çıkarılarak bulunabilen kalanında 1–4 arası hücre yok. İl yaş grubu için en az 100 kayıt ve her grupta en az 5 kayıt arandı. İl-yıl sayıları, başka olay niteliği olmadan yayımlanır.

| Dağılım | Saklanan yıl sayısı | Tüm dönem grup toplamları (arayüz sırası) |
|---|---:|---|
| age | 10 | 345, 620, 765, 615, 290, 275, 2275, 572 |
| adult | 10 | 345, 4840, 572 |
| relation | 2 | 2492, 498, 937, 527, 473, 830 |
| protection | 4 | 181, 4404, 1172 |
| status | 12 | 1984, 211, 223, 534, 117, 2688 |
| reason | 4 | 1264, 473, 344, 224, 1308, 2144 |
| month | 2 | 469, 452, 462, 442, 520, 473, 443, 539, 543, 472, 453, 489 |
| season | 2 | 1410, 1424, 1455, 1468 |
