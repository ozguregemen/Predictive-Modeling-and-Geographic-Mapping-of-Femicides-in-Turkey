# Veri doğrulama raporu

Kaynak `merged_femicide_df_fixed_turkish.csv`. 5853 kayıt, 17 yıl, 81 il. Haritada 5542, il bilgisi eksik 311. Yıllık ortalama 344,29.

## Kaynaklar arası kontroller

- Birleşik tabloda eksik veya bozuk tarih yok. Noktalı harf normalizasyonuyla eşleşen satırlar {}. Eşleşmeyen bilinen il yok.
- Birebir yinelenen fazla satır 0. Ad, soyad, yaş, il ve tarih anahtarında tekrar 0. Aynı normalleştirilmiş ad ve soyad (her biri en az üç karakter), aynı bilinen il ve en çok iki gün farkla 2 aday çift. Bu tarama kesin kimlik tespiti sağlamaz. Satır silinmedi.
- Özgün eşleştirme günlüğünde 1643 kaynak çifti var. İki dolu il alanı farklı olan 20, iki sayısal yaş farklı olan 30, tarihleri farklı olan 584 çift var. Farklılıklar tek başına hatalı eşleşme kanıtı değildir.
- Eski il tablosu 2008–2023 döneminde. Normalleştirme sonrası bu yıllarda farklı il-yıl hücresi sayısı 0.
- İngilizce CSV ile tarih ve il sıralaması uyumlu. İngilizce No iken açık Yok olmayan kayıt sayısı 34.
- Geçersiz −1 yaş sayısı 0. Sayısal sıfır geçerli yaş kabul edildi. Yaş bilgisi belirsiz 648.
- TÜİK ham CSV ile temiz serinin ortak analiz dönemindeki tüm nüfusları karşılaştırıldı. 1312 il/ülke-yıl girdisi. Her yıl il toplamı ülke nüfusuyla eşit.

## Yıllık denge

| Yıl | Türkiye | Haritada | İl bilinmiyor | Toplam nüfus |
|---|---:|---:|---:|---:|
| 2008 | 68 | 68 | 0 | 71517100 |
| 2009 | 120 | 119 | 1 | 72561312 |
| 2010 | 333 | 329 | 4 | 73722988 |
| 2011 | 272 | 265 | 7 | 74724269 |
| 2012 | 251 | 188 | 63 | 75627384 |
| 2013 | 304 | 215 | 89 | 76667864 |
| 2014 | 356 | 267 | 89 | 77695904 |
| 2015 | 368 | 310 | 58 | 78741053 |
| 2016 | 372 | 372 | 0 | 79814871 |
| 2017 | 424 | 424 | 0 | 80810525 |
| 2018 | 457 | 457 | 0 | 82003882 |
| 2019 | 477 | 477 | 0 | 83154997 |
| 2020 | 401 | 401 | 0 | 83614362 |
| 2021 | 423 | 423 | 0 | 84680273 |
| 2022 | 398 | 398 | 0 | 85279553 |
| 2023 | 410 | 410 | 0 | 85372377 |
| 2024 | 419 | 419 | 0 | — |

## Açıklama denetimi

Her dağılımın yayımlanan satırlarında ve yıllar genelinden çıkarılarak bulunabilen kalanında 1–4 arası hücre yok. İl yaş grubu için en az 100 kayıt ve her grupta en az 5 kayıt arandı. İl-yıl sayıları, başka olay niteliği olmadan yayımlanır.

| Dağılım | Saklanan yıl sayısı | Tüm dönem grup toplamları (arayüz sırası) |
|---|---:|---|
| age | 9 | 347, 624, 766, 616, 290, 274, 2288, 648 |
| adult | 10 | 347, 4858, 648 |
| relation | 2 | 2564, 509, 963, 548, 492, 777 |
| protection | 4 | 182, 4448, 1223 |
| status | 12 | 2005, 215, 223, 537, 117, 2756 |
| reason | 3 | 1272, 501, 377, 244, 1457, 2002 |
| month | 2 | 478, 462, 473, 450, 528, 482, 450, 546, 553, 477, 458, 496 |
| season | 2 | 1436, 1451, 1478, 1488 |
