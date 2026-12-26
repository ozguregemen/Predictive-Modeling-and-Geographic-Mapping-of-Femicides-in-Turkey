import {
  $,
  state as s,
  t,
  num,
  pct,
  summary,
  period,
  geo,
  stats,
  years,
  range,
  sum,
  nationwideShare,
  noPop,
  populationPeriod,
  fold,
  allTime,
  provinces,
} from './data.js'
import { icon, btn, dateBtn, png, metricSwitch, tip, hideTip, popText } from './ui.js'
import { series } from './charts.js'

const palette = ['#f8ebe9', '#f4d6d6', '#efb5b9', '#e48794', '#bb435f', '#a5264c', '#6d0f32']
let paths,
  project,
  zoom = 1,
  pan = [0, 0],
  drag,
  moved = false
const W = 1060,
  H = 440
// Spherical Lambert conformal conic, standard parallels at 36 and 42 degrees.
function geometry() {
  const rad = Math.PI / 180,
    f = (a) => Math.tan(Math.PI / 4 + (a * rad) / 2)
  const n = Math.log(Math.cos(36 * rad) / Math.cos(42 * rad)) / Math.log(f(42) / f(36))
  function raw([lon, lat]) {
    const r = f(lat) ** -n,
      a = n * (lon - 35.5) * rad
    return [r * Math.sin(a), r * Math.cos(a)]
  }
  const rings = geo.features.map(({ geometry: g, properties: p }) => [
    p.name,
    g.type === 'Polygon' ? g.coordinates : g.coordinates.flat(),
  ])
  const points = rings.flatMap(([, rs]) => rs.flat().map(raw))
  const bounds = [0, 1].map((i) => [
    Math.min(...points.map((p) => p[i])),
    Math.max(...points.map((p) => p[i])),
  ])
  const factor = Math.min(...bounds.map(([a, b], i) => ((i ? H : W) - 12) / (b - a)))
  project = (p) =>
    raw(p).map((v, i) => +((v - (bounds[i][0] + bounds[i][1]) / 2) * factor + (i ? H : W) / 2).toFixed(2))
  paths = rings.map(([c, rs]) => [c, rs.map((r) => 'M' + r.map(project).join('L') + 'Z').join('')])
}
const labels = {
  İstanbul: [28.8, 41.22],
  Ankara: [32.72, 39.91],
  İzmir: [27.46, 38.3],
  Antalya: [30.53, 37.04],
  Konya: [32.49, 37.9],
  Adana: [35.45, 37.42],
  Diyarbakır: [40.18, 38.01],
  Van: [43.76, 38.55],
  Samsun: [36, 41.25],
  Erzurum: [41.28, 39.96],
  Bursa: [29.03, 40.1],
  Sivas: [37.06, 39.72],
}
export function mapLayout() {
  if (!paths) geometry()
  $('#map').innerHTML = `
  <div class="paper">
    <div class="map-head heading"><h2>${t('İllere göre dağılım', 'Distribution by province')}</h2>
    <div class="tools">${metricSwitch('mode')}${dateBtn()}${png('atlas')}</div></div>
    <div class="map-content">
    <div class="map-area">
      <div class="map-tools"><div class="search">${icon('search', 17)}<input id="search" aria-label="${t('İl ara', 'Search provinces')}" autocomplete="off" placeholder="${t('İl ara', 'Find province')}"><div id="results"></div></div>
        <div class="zoom">${btn('plus', 'plus', t('Yakınlaştır', 'Zoom in'))}${btn('minus', 'minus', t('Uzaklaştır', 'Zoom out'))}${btn('home', 'home', t('Haritayı sıfırla', 'Reset map'))}</div>
      </div>
      <svg id="atlas" viewBox="0 0 ${W} ${H}" role="group" fill-rule="evenodd" font-family="Arial,sans-serif">
      <defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse"><rect width="7" height="7" fill="#eee"/><path d="M0 7L7 0" stroke="#bbb"/></pattern></defs>
      <g id="terrain">${paths.map(([city, d]) => `<path data-city="${city}" d="${d}" stroke="white" stroke-width="1.35" stroke-linejoin="round" role="button" tabindex="0"/>`).join('')}
      <g id="names" pointer-events="none"></g></g></svg>
      <div class="legend"></div>
    </div>
    <aside id="detail" hidden></aside></div>
    <div class="timeline"></div></div>
    <div class="map-meta"><div class="note" id="map-note"></div>
    <div class="credit"><a href="https://www.openstreetmap.org/copyright">© OpenStreetMap ${t('katkıda bulunanları', 'contributors')}</a> · <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL</a></div></div>`
  const atlas = $('#atlas')
  atlas.onpointerover = atlas.onfocusin = (e) => {
    const c = e.target.dataset.city
    if (!c || e.pointerType === 'touch' || drag) return
    const d = summary(c)
    tip(
      e,
      `<b>${c} · ${period()}</b>${num(d.n)} ${t('kayıt', 'records')}<br>${t('Türkiye payı', 'National share')} · ${pct(nationwideShare(d.n))}<br>${t('100 bin kişide', 'Per 100,000')} · ${num(d.rate, 3)}`,
    )
  }
  atlas.onpointerout = atlas.onfocusout = hideTip
  atlas.onpointerdown = (e) => {
    moved = false
    if (zoom > 1) drag = [e.clientX, e.clientY, ...pan]
  }
  atlas.onpointermove = (e) => {
    if (!drag) return
    const dx = e.clientX - drag[0],
      dy = e.clientY - drag[1]
    if (Math.hypot(dx, dy) > 4) {
      moved = true
      hideTip()
      atlas.setPointerCapture(e.pointerId)
      const k = W / atlas.getBoundingClientRect().width
      pan = [drag[2] + dx * k, drag[3] + dy * k]
      transform()
    }
  }
  atlas.onpointerup = atlas.onpointercancel = () => (drag = null)
  atlas.onclick = (e) => {
    if (moved) {
      e.stopPropagation()
      moved = false
    }
  }
  atlas.onkeydown = (e) => {
    if (['Enter', ' '].includes(e.key) && e.target.dataset.city) {
      e.preventDefault()
      e.target.dispatchEvent(new MouseEvent('click', { bubbles: true }))
    }
  }
  const input = $('#search'),
    results = $('#results')
  input.oninput = input.onfocus = () => {
    const found = provinces.filter((c) => fold(c).includes(fold(input.value)))
    results.innerHTML =
      found.map((c) => `<button data-city="${c}">${c}</button>`).join('') ||
      `<p>${t('İl bulunamadı', 'No results')}</p>`
  }
  input.onkeydown = (e) => {
    if (e.key === 'Enter') results.querySelector('button')?.click()
    if (e.key === 'ArrowDown') {
      e.preventDefault()
      results.querySelector('button')?.focus()
    }
    if (e.key === 'Escape') results.innerHTML = ''
  }
  $('.search').onfocusout = (e) => {
    if (!$('.search').contains(e.relatedTarget)) results.innerHTML = ''
  }
  transform()
}
function transform() {
  pan = pan.map((p, i) => Math.max((i ? H : W) * (1 - zoom), Math.min(0, p)))
  $('#terrain').setAttribute('transform', `translate(${pan.join(' ')}) scale(${zoom})`)
  $('#names').setAttribute('visibility', $('#atlas').clientWidth * zoom < 710 ? 'hidden' : 'visible')
  $('#atlas').classList.toggle('pannable', zoom > 1)
  $('[data-act=minus]').disabled = zoom <= 1
  $('[data-act=plus]').disabled = zoom >= 5
}
export function changeZoom(action) {
  const v = action === 'home' ? 1 : Math.min(5, Math.max(1, zoom * (action === 'plus' ? 1.5 : 1 / 1.5)))
  pan = pan.map((p, i) => (p * v) / zoom + ((i ? H : W) / 2) * (1 - v / zoom))
  zoom = v
  transform()
}
function details() {
  const el = $('#detail'),
    c = s.city
  el.hidden = c === 'TR'
  if (el.hidden) {
    el.innerHTML = ''
    return
  }
  const d = summary(c),
    tr = summary()
  el.innerHTML = `<div class="heading"><h3>${c}</h3>${btn('close', 'close', t('İli kaldır', 'Clear province'))}</div>
  <p>${period()} · ${t('Türkiye payı', 'National share')} ${pct(nationwideShare(d.n))}</p>
  <strong>${num(d.n)}</strong> ${t('kayıt', 'records')}
  <div id="cityTrend"></div>
  <dl>${[
    [t('Yıllık ortalama', 'Annual mean'), num(d.average, 1)],
    [
      t('İl başına ortalama¹', 'Mean per province¹'),
      num((tr.n - sum(range(stats.unknown))) / provinces.length, 1),
    ],
    [t('100 bin kişide', 'Per 100,000'), num(d.rate, 3)],
    [t('Türkiye / 100 bin', 'Türkiye / 100,000'), num(tr.rate, 3)],
  ]
    .map(([l, v]) => `<div><dt>${l}</dt><dd>${v}</dd></div>`)
    .join('')}</dl>
  <small>¹ ${t('Dönem toplamı, ili bilinen kayıtlar.', 'Period total, known provinces only.')}</small><a href="#years">${t('Yıllık değişimi incele', 'Explore annual trends')} →</a>`
  series('cityTrend', [c], 'count', 'line', true)
}
export function drawMap() {
  $('#map .date').outerHTML = dateBtn()
  $('#map .switch').outerHTML = metricSwitch('mode')
  const n = range().length,
    rate = s.mode === 'rate'
  const limits = rate
    ? [0.15, 0.3, 0.45, 0.6, 0.8, 1.1]
    : n === 1
      ? [1, 2, 4, 8, 16, 32]
      : [1, 2, 4, 7, 12, 20].map((x) => Math.ceil(x * n))
  const colors = {},
    values = {}
  const lack = rate && summary().rate == null
  $('#atlas').setAttribute(
    'aria-label',
    t('Türkiye il haritası', 'Provinces of Türkiye') +
      ' · ' +
      (rate ? t('100 bin kişide', 'Per 100,000') : t('Kayıt sayısı', 'Records')),
  )
  const total = summary().n
  for (const el of document.querySelectorAll('#atlas [data-city]')) {
    const c = el.dataset.city,
      d = summary(c),
      v = rate ? d.rate : d.n
    const idx = limits.filter((x) => v > x).length
    colors[c] = v == null ? 'url(#hatch)' : v === 0 ? '#ececed' : palette[idx]
    values[c] = idx
    el.setAttribute('fill', colors[c])
    el.setAttribute('aria-pressed', c === s.city)
    el.setAttribute(
      'aria-label',
      c +
        ' · ' +
        period() +
        ' · ' +
        num(d.n) +
        ' ' +
        t('kayıt', 'records') +
        ' · ' +
        pct(total ? (d.n * 100) / total : null) +
        ' · ' +
        t('100 bin kişide ', 'Per 100,000 ') +
        num(d.rate, 3),
    )
    el.setAttribute('stroke', c === s.city ? '#241621' : '#fff')
    el.setAttribute('stroke-width', c === s.city ? 3 : 1.35)
    if (c === s.city) $('#terrain').insertBefore(el, $('#names'))
  }
  $('#names').innerHTML = Object.entries(labels)
    .map(([c, p]) => {
      const [x, y] = project(p)
      return `<text x="${x}" y="${y + 4}" font-size="13" font-weight="600" paint-order="stroke" stroke-width="2.5" stroke-linejoin="round" stroke="${values[c] >= 4 ? colors[c] : '#fff'}" fill="${values[c] >= 4 ? 'white' : '#312329'}" text-anchor="middle">${c}</text>`
    })
    .join('')
  const keys = limits.map((x, i) =>
    rate
      ? '≤' + num(x, 2)
      : i === 0
        ? x === 1
          ? '1'
          : '1–' + x
        : limits[i - 1] + 1 === x
          ? x
          : limits[i - 1] + 1 + '–' + x,
  )
  keys.push('>' + num(limits.at(-1), rate ? 2 : 0))
  $('.legend').innerHTML = lack
    ? `<span>▧ ${noPop()}</span>${btn('covered', '', t('Nüfus dönemi', 'Population period'), period(populationPeriod()[0], populationPeriod().at(-1)) + ' →')}`
    : ['0', ...keys]
        .map((k, i) => `<span><i style="background:${i ? palette[i - 1] : '#ececed'}"></i>${k}</span>`)
        .join('')
  $('#atlas').dataset.key = lack ? noPop() : ['0', ...keys].join('|')
  $('#atlas').dataset.swatches = lack ? '' : ['#ececed', ...palette].join('|')
  const track = $('.timeline')
  const focused = track.contains(document.activeElement) ? document.activeElement.dataset.act : null
  track.innerHTML = `<div class="playback">${btn('prev', 'prev', t('Önceki yıl', 'Previous year'))}${btn('play', s.playing ? 'pause' : 'play', s.playing ? t('Durdur', 'Pause') : t('Yılları oynat', 'Play years'))}${btn('next', 'next', t('Sonraki yıl', 'Next year'))}</div>
  <div class="ticks" role="group" aria-label="${t('Yıllar', 'Years')}">${years.map((y) => `<button aria-label="${y}" data-act="year:${y}" aria-pressed="${y >= s.a && y <= s.b}" class="${allTime() ? 'whole' : ''}"><span>${y}</span></button>`).join('')}</div>`
  const ticks = track.querySelector('.ticks')
  if (!allTime()) {
    const first = ticks.querySelector('[aria-pressed=true]')
    ticks.scrollLeft =
      first.getBoundingClientRect().left -
      ticks.getBoundingClientRect().left -
      ticks.clientWidth / 2 +
      first.clientWidth / 2
  }
  if (focused) track.querySelector('[data-act="' + focused + '"]')?.focus({ preventScroll: true })
  const u = sum(range(stats.unknown))
  $('#map-note').innerHTML =
    `${icon('info', 16)}<div>${period()} · ${t('Haritada', 'Mapped')} <b>${num(summary().n - u)}</b> · ${t('İl bilgisi eksik', 'Province unknown')} <b>${num(u)}</b>. ${rate ? popText() : t('İl ayrıntıları için haritadan bir il seçin.', 'Select a province on the map for details.')} <a href="#method">${t('Kaynaklar ve yöntem', 'Sources and methods')}</a></div>`
  details()
  transform()
}
