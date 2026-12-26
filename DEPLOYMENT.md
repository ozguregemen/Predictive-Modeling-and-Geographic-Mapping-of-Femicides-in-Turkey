# Veri Atlası yayın rehberi

Site tarayıcıda çalışır. Yayında derleme, Python, Dash, veritabanı, API anahtarı veya hesap gerekmez. Python yalnızca yerel veri hazırlama, denetim ve önizleme için kullanılabilir. Bu çalışma uzak depoyu veya yayın ayarlarını değiştirmez.

## Dosyalar

| Konum | İşlev |
|---|---|
| `docs/index.html`, `docs/.nojekyll`, `docs/favicon.svg` | Giriş, doğrudan statik yayın ve simge |
| `docs/css/` | Ana düzen, mobil görünüm, hareket tercihleri ve baskı |
| `docs/js/` | `main.js` etkileşimler, `data.js` hesaplar ve filtreler, `map.js` harita, `charts.js` grafikler ve karşılaştırma, `content.js` iki dilli içerik, `ui.js` ortak denetimler ve indirme |
| `docs/assets/fonts/` | Yerel Inter, Source Serif 4 ve lisans dosyaları |
| `docs/data/` | `statistics.json` ülke ve dağılım tabloları, `city-statistics.json` il sayımları ve nüfuslar, `turkey-map.json` sınırlar |
| `scripts/` | Veri hazırlama ve doğrulama |
| `tests/` | Gizlilik, sayısal doğruluk, tarayıcı ve erişilebilirlik kontrolleri |
| `reports/` | Doğrulama, gizlilik, araştırma ve test raporları |
| `work/` | Yalnızca yerel denemeler ve ekran görüntüleri. Yayına ve sürüm takibine eklemeyin. |

## Yerel çalıştırma

Python 3.10 veya üzeri yeterli. Bağımlılık kurulumu gerekmez. Terminalde proje köküne geçin. Yalnızca `docs` dizinini sunun. Kök dizinde kişisel bilgiler bulunur.

**Windows PowerShell**

```powershell
Set-Location -LiteralPath "$HOME\Downloads\Predictive-Modeling-and-Geographic-Mapping-of-Femicides-in-Turkey"
py -3 -m http.server 8765 --bind 127.0.0.1 --directory docs
```

**Ubuntu**

```bash
cd "$HOME/Downloads/Predictive-Modeling-and-Geographic-Mapping-of-Femicides-in-Turkey"
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs
```

[Önizlemeyi açın](http://127.0.0.1:8765/). Sunucu çalışıyorsa ikinci bir sunucu gerekmez. Terminalde çalışan yerel sunucuyu Ctrl+C ile durdurabilirsiniz. Python başlatıcıları sistemde tanımlı değilse kurulu Python 3 yorumlayıcısının tam yolunu kullanın. PowerShell’de yorumlayıcı yolu tırnak içindeyse başına `&` ekleyin.

## Veri yenileme

1. Mevcut kaynakların ayrı bir yedeğini saklayın. Web sürümü yalnızca `merged_femicide_df_fixed_turkish.csv`, `population_data_2008-2023_cleaned.csv` ve `tr-cities-utf8.json` dosyalarını girdi alır. Kaynak dosyaları hiçbir zaman `docs` altına kopyalamayın.
2. Türkçe birleşik tabloyu aynı sütunlarla, UTF-8 ve CSV kurallarına uygun biçimde hazırlayın. Tarih biçimi gün/ay/yıl olmalı. Bilinmeyen il boş, Unknown veya Bilinmiyor olabilir. Yeni etiketler için sınıflandırma kurallarını inceleyin. Kişi eşleştirme ve web tablosu üretimi farklı işlemlerdir. Web betiği arşivlerden canlı veri çekmez.
3. Nüfus güncellenecekse her yıl için 81 il ile Toplam-Total satırını birlikte sağlayın. Doğrulama için ilgili TÜİK ham CSV’sini de güncel tutun. Dosya adı değişirse `scripts/` altındaki yol tanımlarını uyarlayın. Doğrulayıcı ayrıca eski il tablosu, İngilizce birleşik tablo ve eşleştirme günlüğünü kullanır.
4. Aşağıdaki ilk komut üç JSON’u yeniden üretir. Sonraki komutlar raporu günceller ve mahremiyeti kontrol eder. Kaynaklarda değişiklik yoksa mevcut JSON’lar doğrudan çalışır.

**Windows PowerShell**

```powershell
py -3 -B scripts/prepare_web_data.py
py -3 -B scripts/validate_web_data.py --report
py -3 -B tests/privacy.py
```

**Ubuntu**

```bash
python3 -B scripts/prepare_web_data.py
python3 -B scripts/validate_web_data.py --report
python3 -B tests/privacy.py
```

Üretim bir hata verirse yayına geçmeyin. `--report` olmadan doğrulama yalnızca sonuçları terminalde gösterir. `-O` kullanmayın. Yıl kapsamı değiştiğinde otomatik hesaplanan ekran bilgileriyle birlikte HTML’deki statik SEO ve Open Graph metinlerini, testlerdeki mevcut veri örneklerini ve tarihsel raporları gözden geçirin. Dönem değişince önceki ve yeni yayımların farkından küçük grupların açığa çıkıp çıkmadığını ayrıca inceleyin.

## Tarayıcı ve matematik testleri

Bu bölüm yalnızca geliştirme içindir. Node.js 22.12 veya üzeri önerilir. Sayısal testin paket bağımlılığı yoktur. Tarayıcı testlerinde Playwright 1.62.1, erişilebilirlik testinde axe-core 4.10.3 kullanıldı. Önizleme çalışırken ikinci terminali proje kökünde açın.

```bash
node tests/math.mjs
```

Paketler kurulu değilse isteğe bağlı olarak yerel `work` dizinine kurun. Bu komutlar yayın dizinine bağımlılık eklemez.

**Windows PowerShell, Microsoft Edge kuruluysa**

```powershell
npm install --prefix work --no-save playwright@1.62.1 axe-core@4.10.3
$env:NODE_PATH = (Resolve-Path .\work\node_modules).Path
node tests/browser.cjs http://127.0.0.1:8765/
node tests/accessibility.cjs http://127.0.0.1:8765/
```

**Ubuntu, Chromium ile**

```bash
npm install --prefix work --no-save playwright@1.62.1 axe-core@4.10.3
export NODE_PATH="$PWD/work/node_modules"
export BROWSER_CHANNEL=chromium
./work/node_modules/.bin/playwright install chromium
node tests/browser.cjs http://127.0.0.1:8765/
node tests/accessibility.cjs http://127.0.0.1:8765/
```

Testler yalnızca localhost veya 127.0.0.1 adresinde çalışır. Görüntüler `work/screens/` altındadır. Sonuçlar ve test sınırları [test raporunda](reports/TESTING.md) yer alır.

## GitHub Pages

Önce [gizlilik ve kaynak incelemesini](reports/REVIEW.md) ve [veri doğrulama raporunu](reports/VALIDATION.md) okuyun. Özellikle mevcut herkese açık arşivde kişisel bilgilerin erişilebilir kalacağını dikkate alın. Kaynakların kullanım koşullarını gözden geçirin.

1. Yeni `docs/` dizininin tamamını, `scripts/`, `tests/`, `reports/` ve bu belgeyi kendi sürüm yönetimi sürecinizle `main` dalına aktarın. Gizli `docs/.nojekyll` dosyasını ve font lisanslarını dahil edin. `work/` dizinini eklemeyin.
2. [Depo](https://github.com/ozguregemen/Predictive-Modeling-and-Geographic-Mapping-of-Femicides-in-Turkey) içinde **Settings → Pages** sayfasını açın.
3. **Build and deployment → Source → Deploy from a branch** seçin.
4. **Branch** alanında `main`, klasör alanında `/docs` seçin ve **Save** ile kaydedin. Bu ayarları değiştirmek için depoda yeterli yetki gerekir. [GitHub yayın kaynağı rehberi](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
5. Yayın tamamlandığında [beklenen adresi](https://ozguregemen.github.io/Predictive-Modeling-and-Geographic-Mapping-of-Femicides-in-Turkey/) açın. Bu adres yapılandırma hedefidir. Yayın yapıldığı anlamına gelmez.

## Sorun giderme ve son kontroller

- **Dosyaya çift tıklayınca yüklenmiyor** — ES modülleri ve JSON istekleri için yerel HTTP önizlemesini kullanın.
- **Port dolu** — Çalışan önizlemeyi kullanın veya 8765 yerine boş bir port seçip test adreslerini de güncelleyin.
- **404 veya boş harita** — Dal ve klasörü, dosya adı büyük/küçük harflerini, `docs/index.html` ile üç JSON’un aynı yayında yer aldığını kontrol edin. Tarayıcı ağ sekmesinde isteklerin depo alt yolunda kaldığını doğrulayın.
- **Nüfus oranı boş** — Seçimde nüfusu olmayan yıl varsa oran hesaplanmaz. 2008–2023 kısayolu mevcut veri için kullanılabilir.
- **Demografik grafik boş** — Kısıtlı il veya dönem seçili olabilir. Tüm Türkiye ve tüm yıllar seçimine dönün. Küçük hücreleri açmak için korumaları kaldırmayın.
- **Panoya erişilemiyor** — Paylaş düğmesinin gösterdiği bağlantıyı kopyalayın. Kalıcı paylaşımda yerel adres yerine HTTPS yayın adresini kullanın.
- **Yayın sonrasında** — TR ve EN görünümünü, yenilenen filtre bağlantısını, mobil menüyü, il seçimini, klavye odağını, CSV ve PNG indirmelerini kontrol edin. Destek kurumlarının resmî sayfalarını tekrar doğrulayın. Ağ isteklerinde yalnızca site dosyalarının yüklendiğini, kamuya sunulan JSON’larda olay satırı bulunmadığını ve toplamların raporla örtüştüğünü kontrol edin.
