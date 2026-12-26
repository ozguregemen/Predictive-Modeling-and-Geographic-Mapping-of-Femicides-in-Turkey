import {
  $,
  state as s,
  t,
  num,
  period,
  range,
  summary,
  allTime,
  provinces,
  years,
  cities,
  stats,
  populationPeriod,
  label,
} from './data.js'
const icons = {
  heart: 'M12 21 3 12C-3 5 6-1 12 6 18-1 27 5 21 12Z',
  share:
    'M9 11 16 7M9 13l7 4M9 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0M22 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0M22 19a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  download: 'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  calendar: 'M3 5h18v16H3ZM7 3v4m10-4v4M3 10h18M7 14h2m3 0h2m3 0h.1M7 17h2m3 0h2',
  map: 'm2 6 7-3 6 3 7-3v15l-7 3-6-3-7 3zM9 3v15m6-12v15',
  file: 'M5 2h9l5 5v15H5zM14 2v6h5M9 12h6m-6 4h6',
  pin: 'M20 10q0 5-8 12Q4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  bars: 'M4 20V10h3v10zM11 20V4h3v16zM18 20v-7h3v7z',
  line: 'M3 3v18h18M6 15l5-6 4 3 6-8',
  down: 'm6 9 6 6 6-6',
  next: 'm9 6 6 6-6 6',
  prev: 'm15 6-6 6 6 6',
  menu: 'M3 5h18M3 12h18M3 19h18',
  close: 'M5 5l14 14M5 19 19 5',
  plus: 'M5 12h14M12 5v14',
  minus: 'M5 12h14',
  search: 'M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0M16 16l6 6',
  home: 'M4 9V4h5M15 4h5v5M4 15v5h5M15 20h5v-5',
  reset: 'M4 11a8 8 0 1 1 2 7M4 4v7h7',
  play: 'M7 4v16l13-8z',
  pause: 'M8 5v14M16 5v14',
  info: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 11v6m0-10v.3',
  link: 'M6 18 18 6M6 6h12v12',
}
export const icon = (name, size = 18) =>
  `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" stroke="currentColor" fill="${name === 'play' ? 'currentColor' : 'none'}" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="${icons[name]}"/></svg>`
export const btn = (id, name, title, txt = '', cls = '') =>
  `<button type="button" class="${cls}" data-act="${id}" aria-label="${title}" title="${title}">${name ? icon(name) : ''}${txt}</button>`
export const opt = (id, title, cur) =>
  `<option value="${id}" ${cur === id ? 'selected' : ''}>${title}</option>`
export const citySelect = (id = 'city') =>
  `<select data-select="${id}" aria-label="${t('İl seç', 'Select province')}">${id === 'city' ? opt('TR', t('Türkiye geneli', 'Nationwide'), s.city) : opt('', t('İl ekle', 'Add province'), '')}${provinces
    .filter((c) => id === 'city' || !s.compare.includes(c))
    .map((c) => opt(c, c, id === 'city' ? s.city : ''))
    .join('')}</select>`
export const dateBtn = () =>
  btn(
    'period',
    'calendar',
    t('Dönem seç', 'Choose period'),
    (allTime() ? t('Tüm yıllar', 'All years') : period()) + icon('down', 14),
    'date',
  )
export const png = (id) => btn('png-' + id, 'download', t('PNG olarak indir', 'Download as PNG'))
export function toggle(id, options) {
  return `<div class="switch">${options.map(([k, l, i]) => `<button data-act="${id}:${k}" aria-pressed="${s[id] === k}">${i ? icon(i, 16) : ''}${l}</button>`).join('')}</div>`
}
export const metricSwitch = (id) =>
  toggle(id, [
    ['count', t('Kayıt sayısı', 'Records')],
    ['rate', t('100 bin kişide', 'Per 100,000')],
  ])
export const popText = () =>
  t(
    'Oranlar toplam nüfus üzerinden 100.000 kişi başına hesaplanır.',
    'Rates use the total population per 100,000 inhabitants.',
  ) +
  ' ' +
  t('Nüfus verisi', 'Population coverage') +
  ' · ' +
  period(populationPeriod()[0], populationPeriod().at(-1))
let timer
export function notice(msg) {
  $('#notice').textContent = msg
  clearTimeout(timer)
  timer = setTimeout(() => ($('#notice').textContent = ''), 3400)
}
export function tip(e, html) {
  const el = $('#tip')
  el.innerHTML = html
  el.hidden = false
  const box = e.target.getBoundingClientRect()
  const x = e.clientX || box.x + box.width / 2,
    y = e.clientY || box.y
  el.style.left = Math.max(6, Math.min(x + 14, innerWidth - el.offsetWidth - 8)) + 'px'
  el.style.top =
    Math.max(4, y + el.offsetHeight + 22 > innerHeight ? y - el.offsetHeight - 12 : y + 14) + 'px'
}
export function hideTip() {
  $('#tip').hidden = true
}
export function download(blob, name) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = 'atlas-' + name
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 5000)
}
export function csv() {
  const rows = [
    [
      t('Yıl', 'Year'),
      t('İl', 'Province'),
      t('Kayıt', 'Records'),
      t('Toplam nüfus', 'Total population'),
      t('100 bin kişide', 'Per 100000'),
    ],
  ]
  for (const y of range()) {
    for (const c of ['TR', ...provinces]) {
      const d = summary(c, y, y)
      rows.push([y, label(c), d.n, cities[c].population[years.indexOf(y)] ?? '', d.rate?.toFixed(6) ?? ''])
    }
    rows.push([y, t('İl bilinmiyor', 'Unknown province'), stats.unknown[years.indexOf(y)], '', ''])
  }
  download(
    new Blob(['\ufeff' + rows.map((r) => r.join(',')).join('\r\n')], { type: 'text/csv;charset=utf-8' }),
    period() + '.csv',
  )
}
export async function exportChart(id) {
  const svg = $('#' + id).cloneNode(true)
  if (id === 'atlas') {
    svg.querySelector('#terrain').removeAttribute('transform')
    svg.querySelector('#names').removeAttribute('visibility')
  }
  const { width: w, height: h } = svg.viewBox.baseVal
  svg.setAttribute('width', w)
  svg.setAttribute('height', h)
  svg.querySelectorAll('.hit').forEach((n) => n.remove())
  const image = new Image()
  image.src = URL.createObjectURL(
    new Blob([new XMLSerializer().serializeToString(svg)], { type: 'image/svg+xml' }),
  )
  try {
    await image.decode()
    const canvas = document.createElement('canvas'),
      scale = Math.max(2, 1400 / w)
    canvas.width = w * scale
    canvas.height = (h + 112) * scale
    const ctx = canvas.getContext('2d')
    ctx.scale(scale, scale)
    ctx.fillStyle = 'white'
    ctx.fillRect(0, 0, w, h + 112)
    ctx.fillStyle = '#202124'
    ctx.font = 'bold 16px Inter,Arial'
    ctx.fillText(svg.ariaLabel || svg.getAttribute('aria-label'), 10, 23, w - 20)
    ctx.font = '13px Inter,Arial'
    if (svg.dataset.swatches) {
      const keys = svg.dataset.key.split('|')
      const slot = (w - 20) / keys.length
      svg.dataset.swatches.split('|').forEach((color, i) => {
        ctx.fillStyle = color
        ctx.fillRect(10 + i * slot, 37, 13, 10)
        ctx.fillStyle = '#29262a'
        ctx.fillText(keys[i], 28 + i * slot, 47, slot - 21)
      })
    } else ctx.fillText(svg.dataset.key || '', 10, 48, w - 20)
    ctx.drawImage(image, 0, 60)
    ctx.fillText(
      t('Veri Atlası', 'Data Atlas') + '  ·  ' + period() + '  ·  Anıt Sayaç / Kadın Cinayetleri / TÜİK',
      10,
      h + 89,
      w - 20,
    )
    if (id === 'atlas')
      ctx.fillText(
        '© OpenStreetMap contributors  ·  openstreetmap.org/copyright  ·  ODbL 1.0',
        10,
        h + 106,
        w - 20,
      )
    const blob = await new Promise((resolve) => canvas.toBlob(resolve))
    if (!blob) throw Error('PNG')
    download(blob, id + '-' + period() + '.png')
  } finally {
    URL.revokeObjectURL(image.src)
  }
}
