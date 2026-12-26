import {
  $,
  state as s,
  t,
  num,
  pct,
  period,
  range,
  years,
  cities,
  summary,
  delta,
  noPop,
  stats,
  distribution,
  sum,
  allTime,
  label,
} from './data.js'
import {
  btn,
  icon,
  png,
  citySelect,
  dateBtn,
  toggle,
  metricSwitch,
  tip,
  hideTip,
  opt,
  popText,
} from './ui.js'
const colors = ['#912044', '#226768', '#9b5b16', '#635294', '#364966']
const text = (x, y, value, anchor = 'start', size = 12, fill = '#525259', weight = 400) =>
  `<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}" fill="${fill}" font-weight="${weight}">${value}</text>`
const svg = (id, w, h, title, content, key = '') =>
  `<svg id="${id}Svg" viewBox="0 0 ${w} ${h}" role="group" aria-label="${title}" data-key="${key}" font-family="Arial,sans-serif">${content}</svg>`
const empty = (msg) => `<div class="empty">${icon('info')}${msg}</div>`
const metricName = (rate) => (rate ? t('100 bin kişide', 'Per 100,000') : t('Kayıt sayısı', 'Records'))
const yearLabel = () => t('Yıl', 'Year')
function difference(d) {
  if (d.value == null || d.previous == null) return '—'
  const diff = d.value - d.previous,
    pc = delta(d.value, d.previous)
  return (diff > 0 ? '+' : '') + num(diff) + ' (' + pct(pc) + ')'
}
export function series(id, names, metric = 'count', kind = 'line', mini = false, custom = null) {
  const container = $('#' + id),
    visible = range(),
    rate = metric === 'rate'
  const w = Math.max(220, container.clientWidth || 600),
    h = mini ? 108 : w < 600 ? 238 : 294
  const left = mini ? 26 : rate ? 47 : 38,
    right = w - 16,
    top = mini ? 13 : 25,
    base = h - (mini ? 23 : 35)
  const span = right - left,
    steps = mini ? 2 : 4
  const sets = names.map((c) =>
    visible.map((y) => {
      const j = years.indexOf(y)
      if (custom) return { value: custom[j] }
      return {
        value: rate ? summary(c, y, y).rate : cities[c].counts[j],
        previous: cities[c].counts[j - 1],
      }
    }),
  )
  const peak = Math.max(rate ? 0.1 : 1, ...sets.flat().map((d) => d.value || 0))
  const unit = rate ? 0.1 : peak > 150 ? 25 : peak > 30 ? 5 : 1
  const max = Math.ceil(peak / steps / unit) * steps * unit
  const x = (i) => left + (span * (i + 0.5)) / visible.length,
    y = (n) => base - ((base - top) * n) / max
  const legend = names
    .map((c, i) => `<span><i style="background:${colors[i]}"></i>${label(c)}</span>`)
    .join('')
  const desc = metricName(rate)
  let body = mini ? '' : text(2, 13, desc)
  for (let j = 0; j <= steps; j++) {
    const v = (j * max) / steps
    body +=
      `<path d="M${left} ${y(v)}H${right}" stroke="#e6e2df"/>` +
      text(left - 6, y(v) + 4, num(v, rate ? 1 : 0), 'end', mini ? 10 : 12)
  }
  const every = Math.ceil((visible.length * (mini ? 49 : 42)) / span)
  visible.forEach((v, i) => {
    if (i === visible.length - 1 || (i % every === 0 && visible.length - 1 - i >= every))
      body += text(x(i), base + 18, v, 'middle', mini ? 10 : 12)
  })
  sets.forEach((data, j) => {
    const color = colors[j],
      size = Math.min(55, ((span / visible.length) * 0.78) / names.length)
    let path = '',
      last = false
    data.forEach(({ value: v }, i) => {
      if (v == null) {
        last = false
        return
      }
      if (kind === 'bar') {
        body += `<rect x="${x(i) + size * (j - names.length / 2)}" y="${y(v)}" width="${Math.max(1, size - 1)}" height="${base - y(v)}" fill="${color}"/>`
      } else {
        path += (last ? 'L' : 'M') + x(i) + ' ' + y(v)
        body += `<circle cx="${x(i)}" cy="${y(v)}" r="${mini ? 2.4 : 3.6}" fill="${color}"/>`
      }
      last = true
    })
    if (path)
      body += `<path d="${path}" stroke="${color}" stroke-dasharray="${['none', '8 3', '3 3', '12 3 3 3', '6 3 2 3'][j]}" fill="none" stroke-width="${mini ? 1.8 : 2.5}"/>`
  })
  const tips = visible.map((v, i) => {
    const lines = names.map(
      (name, k) =>
        `${label(name)} · <b>${num(sets[k][i].value, rate ? 3 : 0)}</b>${rate || custom || mini ? '' : ' · ' + difference(sets[k][i])}`,
    )
    body += `<rect role="img" class="hit" data-i="${i}" x="${left + (i * span) / visible.length}" y="${top}" height="${base - top + 5}" width="${span / visible.length}" tabindex="0" fill="transparent" aria-label="${v} ${lines.join(', ').replace(/<\/?b>/g, '')}"/>`
    return `<b>${v}</b><br>${lines.join('<br>')}`
  })
  container.innerHTML =
    (!mini && !custom ? `<div class="keys">${legend}</div>` : '') +
    svg(
      id,
      w,
      h,
      (custom ? categories()[s.category][0] + ' · ' + names[0] : desc) + ' · ' + period(),
      body,
      custom ? '' : names.map(label).join('|'),
    )
  if (!custom) container.querySelector('svg').dataset.swatches = colors.slice(0, names.length).join('|')
  const show = (e) => {
    if (e.target.dataset.i != null) tip(e, tips[e.target.dataset.i])
    else hideTip()
  }
  container.onpointermove = container.onfocusin = container.onclick = show
  container.onpointerleave = container.onfocusout = hideTip
}
export function trend() {
  const names = s.city === 'TR' ? ['TR'] : ['TR', s.city]
  $('#years').innerHTML =
    `<div class="heading"><h2>${t('Yıllara göre değişim', 'Annual trends')}</h2><div class="tools">${citySelect()}${dateBtn()}${toggle(
      'kind',
      [
        ['line', t('Çizgi', 'Line'), 'line'],
        ['bar', t('Sütun', 'Bar'), 'bars'],
      ],
    )}${png('trendSvg')}</div></div>
  <p>${t('Kaynakların kapsamı yıllar içinde değişti. Kayıtlardaki artış, olayların aynı oranda arttığını tek başına göstermez.', 'Source coverage varied by year. An increase in records alone does not establish a corresponding increase in incidents.')}${s.city === 'TR' ? '' : ' ' + t('Grafik yalnızca seçilen ili gösterir. Türkiye geneli aşağıdaki tabloda.', 'The chart shows the selected province only. National figures are in the table below.')}</p>
  <div id="trend" class="plot"></div><details><summary>${t('Yıllık sayılar ve önceki yıla göre değişim', 'Annual counts and year-on-year changes')}</summary>
  <div class="scroll" tabindex="0" role="region" aria-label="${t('Veri tablosu', 'Data table')}"><table><thead><tr><th>${yearLabel()}</th>${names.map((c) => `<th>${c === 'TR' ? 'Türkiye' : c}</th><th>${t('Değişim', 'Change')}</th>`).join('')}</tr></thead>
  <tbody>${range()
    .map(
      (y) =>
        `<tr><th>${y}</th>${names
          .map((c) => {
            const i = years.indexOf(y),
              value = cities[c].counts[i]
            return `<td>${num(value)}</td><td>${difference({ value, previous: cities[c].counts[i - 1] })}</td>`
          })
          .join('')}</tr>`,
    )
    .join('')}</tbody></table></div></details>`
  // A province is drawn on its own scale; next to the national line it would be flat.  
  series('trend', s.city === 'TR' ? ['TR'] : [s.city], 'count', s.kind)
}
const split = (a, b) => t(a, b).split('|')
function categories() {
  const u = t('Bilinmiyor', 'Unknown')
  return {
    age: [
      t('Yaş grupları', 'Age groups'),
      ['0–17', '18–25', '26–35', '36–45', '46–55', '56+', t('Yetişkin, yaş yok', 'Adult, age missing'), u],
    ],
    adult: [
      t('18 yaş sınırı', 'Under 18 and adults'),
      [t('18 yaş altı', 'Under 18'), t('18 ve üzeri', '18 and over'), u],
    ],
    relation: [
      t('Faille yakınlık', 'Relationship to perpetrator'),
      [
        ...split(
          'Eş veya partner|Eski eş veya partner|Aile veya akraba|Tanıdık|Diğer',
          'Spouse or partner|Former partner|Family or relative|Acquaintance|Other',
        ),
        u,
      ],
    ],
    protection: [
      t('Koruma talebi', 'Protection request'),
      [t('Var', 'Yes'), t('Yok', 'No'), t('Belirsiz / bilinmiyor', 'Unclear / unknown')],
    ],
    status: [
      t('Failin durumu', 'Perpetrator status'),
      [
        ...split(
          'Tutuklu|Aranıyor veya kaçak|Süreç devam ediyor|İntihar|Diğer',
          'Under arrest|Wanted or at large|Proceedings ongoing|Suicide|Other',
        ),
        u,
      ],
    ],
    reason: [
      t('Bildirilen gerekçeler', 'Reported motives'),
      [
        ...split(
          'Tartışma|Ayrılık veya boşanma|Kıskançlık veya şüphe|Reddedilme|Diğer veya birden çok',
          'Argument|Separation or divorce|Jealousy or suspicion|Rejection|Other or multiple',
        ),
        u,
      ],
    ],
    month: [
      t('Aylar', 'Months'),
      Array.from({ length: 12 }, (_, i) => new Date(2020, i, 1).toLocaleString(s.lang, { month: 'long' })),
    ],
    season: [t('Mevsimler', 'Seasons'), split('Kış|İlkbahar|Yaz|Sonbahar', 'Winter|Spring|Summer|Autumn')],
  }
}
function bars(values, labels, title) {
  const w = Math.max(255, $('#bars').clientWidth),
    h = values.length * 39 + 10,
    total = sum(values)
  const pad = w < 400 ? 128 : 155
  let body = ''
  values.forEach((v, i) => {
    const y = 39 * i + 6,
      value = num(v) + ' · ' + pct((v / total) * 100)
    body +=
      `<g role="img" aria-label="${labels[i]} ${value}">` +
      text(0, y + 17, labels[i], 'start', w < 400 ? 11 : 13) +
      `<rect x="${pad}" width="${w - pad - 91}" y="${y + 4}" height="16" fill="#f4efed"/><rect x="${pad}" width="${(v / Math.max(...values)) * (w - pad - 91)}" y="${y + 4}" height="16" fill="${i === values.length - 1 && !['season', 'month'].includes(s.category) ? '#78727a' : colors[0]}"/>` +
      text(w - 1, y + 17, value, 'end', w < 400 ? 11 : 12, '#29262a', 600) +
      '</g>'
  })
  $('#bars').innerHTML = svg('bars', w, h, title, body)
}
function histogram() {
  const container = $('#histogram')
  const counts = stats.ageCounts,
    starts = stats.ageStarts
  const w = Math.max(650, container.clientWidth - 12),
    step = w / counts.length
  const title = t('Sayısal yaş dağılımı', 'Distribution of numeric ages')
  const elements = counts.map((v, i) => {
    const name = starts[i] + (starts[i + 1] ? '–' + (starts[i + 1] - 1) : '+')
    const h = (150 * v) / Math.max(...counts),
      x = step * (i + 0.5)
    return `<g role="img" aria-label="${name} · ${num(v)}">
      <rect fill="#912044" x="${i * step + 2}" y="${180 - h}" width="${step - 4}" height="${h}"/>
      ${text(x, 172 - h, num(v), 'middle', 12)}${text(x, 200, name, 'middle', 11)}</g>`
  })
  container.innerHTML = svg(
    'ages',
    w,
    215,
    title + ' · ' + period(),
    elements.join(''),
    t('Kayıt sayısı', 'Records'),
  )
}
export function demographics() {
  const cats = categories(),
    [title, labels] = cats[s.category],
    values = distribution()
  const local = s.city !== 'TR',
    showTrend = !local && range(stats.categories[s.category].annual).some(Boolean)
  const notes = {
    age: t(
      'Kaynak yalnızca yetişkin olduğunu belirtiyorsa sayısal yaş atamadık.',
      'Records indicating only adulthood were not assigned an exact age.',
    ),
    protection: t(
      'Yalnızca açık “Yok” yanıtlarını bu gruba aldık. Bilgi eksikliği, talep olmadığı anlamına gelmez.',
      'Only an explicit “No” counts as such. Missing information does not imply that no request was made.',
    ),
    reason: t(
      'Bu ifadeler kaynaklardaki anlatımları yansıtır. Şiddeti haklı çıkarmaz ve nedensellik göstermez.',
      'These labels reflect source accounts. They neither justify violence nor establish causation.',
    ),
    status: t(
      'Kayıt anındaki bilgi, güncel yargı sonucunu göstermeyebilir.',
      'Status at the time of recording may differ from the final legal outcome.',
    ),
    season: t(
      'Kış aynı takvim yılının aralık, ocak ve şubat aylarını kapsar.',
      'Winter comprises December, January and February of the same calendar year.',
    ),
  }
  $('#demographics').innerHTML =
    `<div class="heading"><h2>${t('Kayıtların özellikleri', 'Record characteristics')}</h2><div class="tools">${citySelect()}${dateBtn()}</div></div>
  <div class="tabs">${Object.entries(cats)
    .map(([k, [l]]) => `<button data-act="category:${k}" aria-pressed="${s.category === k}">${l}</button>`)
    .join('')}</div>
  <p>${notes[s.category] || ''}</p>
  <div class="twocol"><div><div class="heading"><h3>${title} · ${label(s.city)}</h3>${values ? png('barsSvg') : ''}</div><div id="bars">${values ? '' : empty(local ? t('İl düzeyinde yalnızca yeterli kaydı olan illerin tüm dönem yaş özeti yayımlanır.', 'Only all-period age summaries for provinces with sufficient data are released.') : t('Bu dönemde küçük gruplar bulunduğu için dağılım gizlendi.', 'This distribution is withheld because the period includes small groups.'))}</div>
  ${!values ? btn('national', '', t('Tüm Türkiye ve tüm yıllar', 'Nationwide, all years'), t('Tüm Türkiye ve tüm yıllar', 'Nationwide, all years')) : ''}</div>
  <div>${
    local
      ? `<p>${t('İl düzeyinde ayrıntılar mahremiyet için sınırlıdır.', 'Provincial detail is limited to protect privacy.')}</p>${cities[s.city].adult && !values ? btn('local-age', '', t('Yaş özetini aç', 'View age summary'), t('Yaş özetini aç', 'View age summary')) : ''}`
      : `<div class="heading"><h3>${t('Yıllık dağılım', 'Annual counts')}</h3>${showTrend ? png('groupsSvg') : ''}</div>
  ${showTrend ? `<select data-select="group" aria-label="${t('Kategori', 'Category')}">${labels.map((l, i) => opt(i, l, s.group)).join('')}</select><div id="groups"></div>` : ''}
  <small>${t('Boşluklar, küçük grupları korumak için saklanan yılları gösterir.', 'Gaps indicate years withheld to protect small groups.')}</small>`
  }</div></div>`
  if (s.category === 'age' && !local && allTime()) {
    $('#demographics').insertAdjacentHTML(
      'beforeend',
      `<details id="numeric"><summary>${t('Sayısal yaşı bilinen kayıtlar', 'Records with numeric ages')} · ${num(sum(stats.ageCounts))}</summary>
      <p>${t('Yalnızca yaşın sayı olarak belirtildiği kayıtlar dahildir. Aralıkların genişlikleri farklıdır. Sütunlar her gruptaki kayıt sayısını gösterir.', 'Only records with an exact numeric age are included. Group widths vary. Each bar shows the number of records in its group.')}</p>
      ${png('agesSvg')}<div id="histogram" class="scroll" role="region" aria-label="${t('Yaş dağılımı', 'Age distribution')}" tabindex="0"></div></details>`,
    )
    $('#numeric').ontoggle = (e) => {
      if (e.target.open) histogram()
    }
  }
  if (values) bars(values, labels, title + ' · ' + label(s.city) + ' · ' + period())
  if (showTrend)
    series(
      'groups',
      [labels[s.group]],
      'count',
      'line',
      false,
      stats.categories[s.category].annual.map((v) => v?.[s.group] ?? null),
    )
}
export function compare() {
  const rate = s.metric === 'rate',
    names = [...s.compare, 'TR']
  $('#compare').innerHTML =
    `<div class="heading"><h2>${t('İl karşılaştırması', 'Compare provinces')}</h2><div class="tools">${dateBtn()}${metricSwitch('metric')}${s.compare.length && (!rate || range().some((y) => summary('TR', y, y).rate != null)) ? png('comparisonSvg') : ''}</div></div>
    <div class="tools chips">${s.compare.map((c) => btn('remove:' + c, 'close', c + ' · ' + t('Kaldır', 'Remove'), c)).join('')}${s.compare.length < 4 ? citySelect('add') : ''}${s.compare.length ? btn('clear', 'reset', t('Temizle', 'Clear'), t('Temizle', 'Clear'), 'plain') : ''}</div>
    ${
      s.compare.length
        ? `<label class="include"><input type="checkbox" data-select="country" ${s.country ? 'checked' : ''}>${t('Grafikte Türkiye genelini de göster', 'Include Türkiye in the chart')}</label><div id="comparison" class="plot"></div>
    <div class="scroll" tabindex="0" role="region" aria-label="${t('Veri tablosu', 'Data table')}"><table><thead><tr>${[t('Bölge', 'Area'), t('Toplam', 'Total'), t('Yıllık ortalama', 'Annual mean'), metricName(true), ...(allTime() ? categories().adult[1] : [])].map((h) => `<th>${h}</th>`).join('')}</tr></thead>
    <tbody>${names
      .map((c) => {
        const d = summary(c),
          ages = c === 'TR' ? stats.categories.adult.total : cities[c].adult
        return `<tr><th>${label(c)}</th><td>${num(d.n)}</td><td>${num(d.average, 2)}</td><td>${num(d.rate, 3)}</td>${allTime() ? [0, 1, 2].map((i) => `<td>${num(ages?.[i])}</td>`).join('') : ''}</tr>`
      })
      .join('')}</tbody></table></div>
    <p class="note">${popText()}. ${t('Tablonun son satırı Türkiye genelini gösterir. Boşluklar ve tireler eksik nüfusu veya gizlenen yaş bilgisini gösterir.', 'The last row gives figures for Türkiye. Gaps and dashes indicate unavailable population data or withheld age data.')}</p>`
        : empty(
            t('Karşılaştırmak için en fazla dört il ekleyin.', 'Choose up to four provinces to compare.'),
          )
    }`
  if (s.compare.length) {
    if (rate && !range().some((y) => summary('TR', y, y).rate != null))
      $('#comparison').innerHTML = empty(noPop())
    else series('comparison', s.country ? names : s.compare, s.metric)
  }
}
