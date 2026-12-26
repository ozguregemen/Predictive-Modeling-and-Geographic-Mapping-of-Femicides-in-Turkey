import { $, state as s, t, num, period, extent, stats, summary, sum, provinces, years } from './data.js'
import { icon, btn, popText } from './ui.js'
const repo =
  'https://github.com/ozguregemen/Predictive-Modeling-and-Geographic-Mapping-of-Femicides-in-Turkey'
const link = (href, title) => `<a href="${href}" rel="noreferrer">${title} ${icon('link', 14)}</a>`
export const sections = () => ({
  overview: t('Genel bakış', 'Overview'),
  map: t('Harita', 'Map'),
  years: t('Yıllık analiz', 'Annual trends'),
  demographics: t('Demografi', 'Demographics'),
  compare: t('İl karşılaştırma', 'Compare provinces'),
  method: t('Metodoloji', 'Methodology'),
  about: t('Hakkında', 'About'),
  help: t('Destek al', 'Get help'),
})
export function header() {
  const links = sections()
  const item = (k) => `<a href="#${k}">${links[k]}</a>`
  $('#header').innerHTML =
    `<a class="skip" href="#overview">${t('İçeriğe geç', 'Skip to content')}</a><div class="wrap top">
  <a class="brand" href="#overview"><img src="./favicon.svg" alt="" width="34" height="34">${t('Veri Atlası', 'Data Atlas')}</a>
  <nav id="nav" aria-label="${t('Ana menü', 'Main navigation')}">${item('overview')}${item('map')}
    <div class="dropdown"><button id="analysis" aria-expanded="false" data-act="analysis">${t('Analizler', 'Analysis')} ${icon('down', 14)}</button><div>${item('years')}${item('demographics')}</div></div>
    ${item('compare')}${item('method')}${item('about')}</nav>
  <div class="right"><div class="lang"><button data-act="tr" aria-pressed="${s.lang === 'tr'}" lang="tr">TR</button><span>/</span><button data-act="en" aria-pressed="${s.lang === 'en'}" lang="en">EN</button></div>
  <a class="help" href="#help">${icon('heart', 17)}${links.help}</a>
  <button id="hamburger" data-act="menu" aria-controls="nav" aria-expanded="false" aria-label="${t('Menü', 'Menu')}">${icon('menu', 22)}</button></div></div>`
}
export function intro() {
  const coverage = period(...extent()),
    total = summary('TR', ...extent())
  const title = t("Türkiye'de Kadın Cinayetleri", 'Femicide in Türkiye')
  document.title = title + ' | ' + t('Veri Atlası', 'Data Atlas')
  const subtitle = t(
    coverage +
      ' yılları arasındaki kadın cinayetlerine ilişkin verilerin coğrafi ve istatistiksel incelemesi.',
    'A geographic and statistical analysis of femicide records in Türkiye, ' + coverage + '.',
  )
  $('meta[name=description]').content = subtitle
  $('#intro').innerHTML = `<div class="heading opening"><div>
  <div class="eyebrow">${t('Veri analizi', 'Data analysis')} <i></i> ${coverage}</div>
  <h1>${title}</h1><p>${subtitle}</p></div>
  <div class="tools intro-actions">${btn('share', 'share', t('Görünümü paylaş', 'Share view'), t('Paylaş', 'Share'))}${btn('csv', 'download', t('Seçilen dönemi CSV olarak indir', 'Download selected period as CSV'), t('Veriyi indir', 'Download data'), 'accent')}</div></div>
  <dl class="stats">${[
    ['file', t('Toplam kayıt', 'Total records'), num(total.n)],
    ['calendar', t('İncelenen yıl', 'Years covered'), num(years.length)],
    ['map', t('İncelenen il', 'Provinces covered'), num(provinces.length)],
    ['bars', t('Yıllık ortalama', 'Annual mean'), num(total.average, 1)],
    ['pin', t('İl bilgisi olan kayıt', 'Records with province'), num(total.n - sum(stats.unknown))],
  ]
    .map(([i, l, v]) => `<div><dt>${icon(i, 18)}${l}</dt><dd>${v}</dd></div>`)
    .join('')}</dl>`
}
export function help() {
  const title = sections().help
  const resources = [
    [
      '112',
      t(
        'Acil tehlike varsa Türkiye’de 112 Acil Çağrı Merkezi’ni arayın.',
        'In immediate danger in Türkiye, call the 112 Emergency Call Centre.',
      ),
      `<a href="tel:112">${t('112’yi ara', 'Call 112')}</a>`,
    ],
    [
      'ALO 183',
      t(
        'Şiddet bildirimleri, yönlendirme ve danışmanlık için ücretsiz hat 7 gün 24 saat açık.',
        'This free, 24-hour line offers guidance and takes reports of violence.',
      ),
      `<a href="tel:183">${t('183’ü ara', 'Call 183')}</a> · ${link('https://aile.gov.tr/alo-183/alo183pages/hakkinda/', t('Bilgi', 'Details'))}`,
    ],
    [
      'KADES',
      t(
        'Kadınlar HAYAT 112 Acil uygulamasındaki KADES üzerinden acil yardım çağrısı gönderebilir.',
        'Women can use KADES in the HAYAT 112 Acil app to request emergency help.',
      ),
      link(
        'https://www.kadisehri.gov.tr/hayat-112-acil-mobil-uygulamasi-kamu-spotu-yayinda-merkezicerik',
        t('Resmî duyuru', 'Official announcement'),
      ),
    ],
    [
      'ŞÖNİM',
      t(
        'İlinizdeki Şiddet Önleme ve İzleme Merkezinin adres ve telefon bilgilerine ulaşın.',
        'Find your local Violence Prevention and Monitoring Centre.',
      ),
      link(
        'https://www.aile.gov.tr/iletisim/bakanlik-iletisim-bilgileri/sonim/',
        t('Merkezleri bul', 'Find a centre'),
      ),
    ],
    [
      'Mor Çatı',
      t(
        'Kadın Sığınağı Vakfına hafta içi 10.00–16.30 arasında ulaşabilirsiniz.',
        'The Women’s Shelter Foundation is available on weekdays from 10:00 to 16:30.',
      ),
      `<a href="tel:+902122925232">0212 292 52 32</a> · ${link(t('https://morcati.org.tr/bize-ulasin/', 'https://en.morcati.org.tr/contact-us/'), t('İletişim', 'Contact'))}`,
    ],
  ]
  $('#help').innerHTML =
    `<h2>${title}</h2><p>${t('Bu site başvuru almaz. Türkiye’deki destek seçenekleri için ilgili kuruma doğrudan ulaşabilirsiniz.', 'This site cannot receive requests for assistance. Contact the services in Türkiye directly.')}</p>
  ${resources.map(([name, desc, action]) => `<div class="resource"><h3>${name}</h3><div>${desc}</div><div>${action}</div></div>`).join('')}
  <p>${link('https://aile.gov.tr/ksgm/siddete-maruz-kalindiginda', t('Aile ve Sosyal Hizmetler Bakanlığı · Başvuru yolları', 'Ministry of Family and Social Services · Ways to get help'))}</p>`
}
export function info() {
  $('#method').innerHTML = `<h2>${t('Veri kaynakları ve metodoloji', 'Data sources and methodology')}</h2>
  <p>${t('Bu çalışma, kamuya açık iki arşivden derlenen kayıtları inceler. Resmî ulusal istatistik niteliği taşımaz ve her olayı kapsamayabilir. Bir kaydın varlığından ya da yokluğundan kişisel risk çıkarılamaz.', 'This study examines records compiled from two public archives. Coverage may be incomplete. The figures are not official national statistics and cannot establish individual risk.')}</p>
  ${[
    [
      t('Kaynaklar ve kapsam', 'Sources and coverage'),
      link('https://anitsayac.com/', 'Anıt Sayaç') +
        t(
          ' arşivindeki bağlantılar izlenerek ayrıntı sayfalarının etiketli alanları okundu. Kadın Cinayetleri arşivinde (kadincinayetleri.org/list) liste metni ayrıştırıldı. Python, requests, Beautiful Soup ve düzenli ifadeler kullanıldı. İkinci kaynağın yerel tablosu yalnızca 2010–2019 yıllarını kapsıyor. Bu kapsam farkı karşılaştırmaları etkiler.',
          ' provided labelled fields from linked archive pages. The Kadın Cinayetleri archive (kadincinayetleri.org/list) was parsed from list text using Python, requests, Beautiful Soup and regular expressions. The local table from the second archive covers only 2010–2019. Coverage differences affect comparisons.',
        ),
    ],
    [
      t('Temizleme ve eşleştirme', 'Cleaning and matching'),
      t(
        'Birleştirme işlemi noktalama artıklarını temizler, alanları ortak düzene getirir ve aynı ad, soyad, yaş, tarih ve ile sahip satırlardan ilkini tutar. İki kaynaktaki kayıtlar, tarihleri en çok iki gün farklıysa ve adları uyuşuyorsa eşleştirilir. Ad ve soyad birebir aynı olabilir, bir tarafta yalnızca baş harflerle yazılmış olabilir ya da yazımı az farklı olabilir. Elle incelenen çiftlerde verilen karar bu kuralın önüne geçer. İlk kaynak önceliklidir. İlk kaynakta gerekçe veya fail yakınlığı bilinmiyorsa ikinci kaynaktaki bilgi kullanılır. Çelişen sayısal yaşlarda büyük değer seçilir. Bu kurallar farklı kişileri birleştirebilir veya tekrarları kaçırabilir. Web sürümü Türkçe birleşik dosyadan başlar, yeniden kişi eşleştirmesi yapmaz.',
        'The pipeline removes formatting artefacts, aligns columns and keeps the first row for an identical name, surname, age, date and province. Records from the two sources are matched when their dates are at most two days apart and their names agree: identical, reduced to initials on one side or spelled slightly differently. Decisions made by hand for reviewed pairs override this rule. The first source takes precedence. Where it gives no motive or relationship, the second source fills the gap. The higher of two conflicting numeric ages is kept. These rules may merge different people or miss duplicates. The web version starts from the Turkish merged file without matching people again.',
      ),
    ],
    [
      t('Coğrafya, nüfus ve değişim', 'Geography, population and change'),
      t(
        'İl adlarında Unicode işaretlerini ve I, İ, ı, i biçimlerini eşitleyip 81 GeoJSON adıyla karşılaştırdık. tr-cities-utf8.json sınırlarını Lambert konformal konik projeksiyonla çizdik. Koordinatları beş ondalık basamağa yuvarladık. İli bilinmeyenler yalnızca ülke toplamında. Sıfır, o il ve yılda kayıt bulunmadığı anlamına gelir. ',
        'We normalised Unicode marks and all forms of Turkish I, then matched the 81 GeoJSON names. The map uses tr-cities-utf8.json with a Lambert conformal conic projection. Coordinates were rounded to five decimal places. Unknown provinces count only in national figures. Zero indicates no record for that province and year. ',
      ) +
        link('https://veriportali.tuik.gov.tr/', t('TÜİK · ADNKS', 'TurkStat · ABPRS')) +
        ' · ' +
        link('https://github.com/cihadturhan/tr-geojson', 'tr-geojson') +
        ' · ' +
        link('./data/turkey-map.json', t('İl sınırlarını indir', 'Download boundaries')) +
        ' · ' +
        popText() +
        '. ' +
        t(
          'Dönem kayıt toplamını aynı dönemdeki yıllık nüfusların toplamına bölüp 100.000 ile çarptık. Kadın nüfusunu payda olarak kullanmadık. Nüfus eksikse oran, önceki sayı sıfır veya eksikse yüzde değişim hesaplanmaz.',
          'We divide records by the sum of annual populations for the same period and multiply by 100,000. The denominator covers all residents. Missing population precludes a rate. Missing or zero prior counts preclude percentage change.',
        ),
    ],
    [
      t('Yaş, kategoriler ve mahremiyet', 'Age, categories and privacy'),
      t(
        'Yaş aralıklarının iki ucu dahildir. 18 yaş yetişkin grubundadır. Sadece reşitlik bilgisi varsa kesin yaş atamadık. Geçersiz yaşı bilinmeyen saydık. Koruma talebinde açık ifadeleri esas aldık. İlişki, gerekçe ve fail durumunda yaygın etiketleri grupladık, diğer ifadeleri birleştirdik. Küçük hücreleri (1–4) veya bunların fark yoluyla bulunabileceği dağılımları yayımlamadık. İl düzeyinde yalnızca tüm dönem için en az 100 kaydı ve her yaş sınıfında en az 5 kaydı bulunan illerin üçlü yaş dağılımı gösterilir.',
        'Age bins include both endpoints. Age 18 counts as adult. We retained adult status without inferring exact ages and treated invalid ages as unknown. Protection requests require explicit wording. Common labels for relationships, motives and perpetrator status were grouped, with remaining labels pooled. We withhold sensitive distributions containing counts of 1–4 and guard against recovery by subtraction. Provincial age summaries require 100 records across the entire period and at least five in each of three groups.',
      ),
    ],
  ]
    .map(([l, p]) => `<details><summary>${l}</summary><p>${p}</p></details>`)
    .join('')}`
  $('#about').innerHTML = `<h2>${t('Proje hakkında', 'About this project')}</h2><div class="about"><div>
  <p>${t('Özgür Egemen ve Muhammed Koç, bu bağımsız çalışmaya 2024 yılında, Türkiye’de kadın cinayetlerine ilişkin dağınık kayıtları bir arada incelemek ve toplumsal farkındalığa katkı sunmak için başladı. Amaç, okurların, araştırmacıların ve sivil toplum kuruluşlarının aynı veriyi farklı yıllar ve iller üzerinden inceleyebilmesi.', 'Özgür Egemen and Muhammed Koç began this independent project in 2024 to bring together dispersed records of femicide in Türkiye and support public awareness. Readers, researchers and civil society groups can examine the same evidence across years and provinces.')}</p>
  <p>${t('Python ile hazırlanan tablolar tarayıcıda JavaScript, SVG ve GeoJSON ile görselleştiriliyor. Gelecek çalışmalar için öncelikler kaynaklar arasındaki uyuşmazlıkları incelemek, kapsam değişikliklerini belgelemek ve nüfus serisini genişletmek.', 'Tables prepared in Python are visualised in the browser using JavaScript, SVG and GeoJSON. Future priorities include reviewing conflicting records, documenting changes in coverage and extending the population series.')}</p></div>
    <div><h3>Özgür Egemen</h3><p>${link('https://github.com/ozguregemen', 'GitHub')}</p>
  <h3>Muhammed Koç</h3><p>${link('https://github.com/muhammedkocc45', 'GitHub')}</p>
  ${link(repo, t('Proje deposu', 'Repository'))}
  <p><small>${t('Özgün depoda kişisel bilgiler içeren arşiv dosyaları bulunur.', 'The original repository includes archive files containing personal data.')}</small></p></div></div>`
  $('footer').innerHTML =
    `<div class="wrap heading"><a href="#overview">↑ ${t('Başa dön', 'Back to top')}</a>${btn('reset', 'reset', t('Filtreleri sıfırla', 'Reset filters'), t('Filtreleri sıfırla', 'Reset filters'))}<a href="#help">${sections().help}</a></div>`
}
