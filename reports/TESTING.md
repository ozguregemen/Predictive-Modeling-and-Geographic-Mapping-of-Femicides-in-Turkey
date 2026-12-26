# Yerel test sonuçları

Test tarihi 26 Aralık 2026. Windows üzerinde Playwright 1.62.1 ve Microsoft Edge’in Chromium motoru kullanıldı. Statik sunucu yalnızca `docs/` içeriğini hem yerel kökte hem depo adıyla başlayan alt yolda sundu. Asıl GitHub Pages ortamında işlem yapılmadı.

| Denetim | Sonuç |
|---|---|
| `scripts/validate_web_data.py --report` | Geçti. Yıllık sayılar, il toplamları, bilinmeyenler, 81 il, yaş sınırları, nüfusların ham tabloyla karşılaştırılması ve saklanan hücrelerin tamamlayıcı toplamları denetlendi. |
| `tests/math.mjs` | Geçti. 153 tarih aralığı × 81 il ile 12.393 birleşim. Toplam, yıllık ortalama, nüfus ağırlıklı oran, sıfır veya eksik payda, yüzde değişim ve yayımlanabilen ulusal dağılımlar denetlendi. |
| `tests/privacy.py` | Geçti. Kamusal dosya biçimleri, sayısal veri şeması, kimlik alanları, ad eşleşmeleri ve izleme belirtileri tarandı. |
| `tests/browser.cjs` | Yedi görünüm geçti. İstek, konsol veya JavaScript hatası saptanmadı. Ayrı hata testinde kasıtlı HTTP 500 ile yükleme uyarısı ve destek bağlantısı kontrol edildi. |
| `tests/accessibility.cjs` | axe-core 4.10.3 ile 1440 ve 360 pikselde ilk ekran, nüfus modu ve tarih seçici için WCAG A ve AA kurallarında altı tarama yapıldı. Son turda otomatik ihlal bulunmadı. |

## Görsel ve etkileşim kontrolleri

1920×1080, 1440×900, 1366×768, 1024×768, 768×1024, 390×844 ve 360×800 boyutlarında ekran görüntüleri alındı ve incelendi. Ek olarak tablet ve telefonlarda dokunma benzetimi, seçili il paneli, mobil menü, uzun sayfa, grafik indirmeleri ve baskı görünümü kontrol edildi. Görüntüler yerel `work/screens/` dizinindedir.

- Her boyutta 81 il, genel sayfa taşması, iç bağlantı hedefleri, 2024 sayısı, eksik nüfus görünümü, yakınlaştırma, arama, İzmir seçimi, 2012–2015 dönemi, dil ve seçim koruması, sütun grafik, koruma talebi dağılımı, dört il ve Türkiye serisi, karşılaştırmayı temizleme ve paylaşım bağlantısından geri yükleme denendi.
- 1440 ve 390 pikselde oynatıp durdurma, ileri ve geri gitme, haritadan Ankara seçimi, grafik bilgi kutusu, CSV ve altı PNG indirmesi denendi. PNG imzası ve dosya boyutu, CSV satır sayısı ve kimlik sütunu belirtisi denetlendi. Masaüstünde harita bilgi kutusu, klavye ile il seçimi ve sekiz kategori ayrıca kontrol edildi.
- İlk turda tarih ve ölçü düğmelerinde eski seçimin kalması düzeltildi. Lejantın ilk aralığı, il adı okunabilirliği, dar ekran zaman çizelgesi, grafik ekran okuyucu rolleri ve indirilen görsellerin renk anahtarları iyileştirildi.

## Dış bağlantılar

Bakanlığın [destek başvuruları](https://aile.gov.tr/ksgm/siddete-maruz-kalindiginda), [ALO 183](https://aile.gov.tr/alo-183/alo183pages/hakkinda/) ve [ŞÖNİM](https://www.aile.gov.tr/iletisim/bakanlik-iletisim-bilgileri/sonim/) sayfaları ile [HAYAT 112 ve KADES duyurusu](https://www.kadisehri.gov.tr/hayat-112-acil-mobil-uygulamasi-kamu-spotu-yayinda-merkezicerik) kontrol edildi. [Mor Çatı Türkçe](https://morcati.org.tr/bize-ulasin/) ve [İngilizce](https://en.morcati.org.tr/contact-us/) iletişim sayfalarının içeriği web taramasında doğrulandı. Yerel otomatik isteklere bu iki adres 403, OpenStreetMap telif sayfası 429 verdi. Bunlar her ağdan erişimi doğrulanmış sayılmadı. İkinci veri arşivinin eski liste adresi 405 verdi ve etkin bağlantı yapılmadı. Acil hatlar aranmadı.

## Sınırlar

Fiziksel telefonlar, farklı tarayıcı motorları, gerçek ekran okuyucu oturumu, fiziksel çıktılar, canlı Pages yayını ve Ubuntu komutları denenmedi. Otomatik tarama tam WCAG uygunluğu belgesi sağlamaz. Kişi düzeyindeki olay doğruluğu ve tarihsel model performansı doğrulanmadı. Yeniden üretim kontrolleri mevcut yerel kaynaklara dayanır.

## Rapor tarihinden sonraki değişiklikler

Yukarıdaki sonuçlar sitenin ilk sürümüne ve 5.757 kayıtlı veriye aittir. Aynı gün içinde birleştirme kuralı, kaynak tabloları ve sitenin üç davranışı değişti. Güncel veri 5.853 kayıt içeriyor.

- `scripts/validate_web_data.py --report` ve `tests/privacy.py` güncel veriyle yeniden çalıştırıldı ve geçti.
- `tests/browser.cjs` içindeki beklenen sayılar güncel veriye göre düzeltildi. `tests/math.mjs`, `tests/browser.cjs` ve `tests/accessibility.cjs` yeniden çalıştırılmadı. Kullanılan makinede Node.js kurulu değildi.
- Değişen üç davranış yerel önizlemede elle denendi: oran grafiğinin ekseni, il seçildiğinde yıllık grafiğin yalnızca o ili göstermesi ve tüm yıllar seçiliyken oran moduna geçince dönemin nüfus verisi olan yıllara inmesi. Konsol hatası görülmedi.
- Erişilebilirlik taraması oran modunu varsayılan dönemde açıyor. Bu adım artık taralı harita yerine 2008–2023 dönemini gösteriyor. Tarama bu durumda yinelenmedi.
