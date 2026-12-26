import {
  $,
  state as s,
  t,
  years,
  extent,
  provinces,
  load,
  defaults,
  updateUrl,
  populationPeriod,
  allTime,
  summary,
  period,
} from './data.js'
import { header, intro, info, help, sections } from './content.js'
import { drawMap, mapLayout, changeZoom } from './map.js'
import { trend, demographics, compare } from './charts.js'
import { btn, opt, notice, hideTip, exportChart, csv } from './ui.js'

let ready = false,
  clock,
  active = 'overview'
const dialog = $('#period')
function current() {
  const ids = Object.keys(sections())
  active =
    ids.filter((k) => $('#' + k).getBoundingClientRect().top < Math.min(200, innerHeight * 0.3)).at(-1) ||
    'overview'
  if (scrollY + innerHeight >= document.documentElement.scrollHeight - 2) active = 'help'
  document.querySelectorAll('header a[href^="#"]').forEach((a) => {
    if (a.hash === '#' + active) a.setAttribute('aria-current', 'location')
    else a.removeAttribute('aria-current')
  })
  $('#analysis').classList.toggle('active', ['years', 'demographics'].includes(active))
}
function jump() {
  const k = location.hash.slice(1)
  if (Object.hasOwn(sections(), k)) $('#' + k).scrollIntoView()
}
function render(full = false, part = '') {
  hideTip()
  if (full) {
    document.documentElement.lang = s.lang
    header()
    intro()
    mapLayout()
    info()
    help()
  }
  if (!part || part === 'map') drawMap()
  if (!part || part === 'years') trend()
  if (!part || part === 'demographics') demographics()
  if (!part || part === 'compare') compare()
  for (const name of ['map', 'years', 'demographics', 'compare']) {
    const area = $('#' + name)
    if (!area.querySelector('.jump-tools')) {
      area.insertAdjacentHTML(
        'beforeend',
        `<div class="jump-tools">${btn('share:' + name, 'share', t('Bu görünümü paylaş', 'Share this view'), t('Bu görünümü paylaş', 'Share this view'), 'plain')}${btn('reset', 'reset', t('Filtreleri sıfırla', 'Reset filters'), t('Filtreleri sıfırla', 'Reset filters'), 'plain')}</div>`,
      )
    }
  }
  updateUrl()
  current()
}
function stop() {
  if (!s.playing) return
  clearInterval(clock)
  s.playing = false
  drawMap()
}
function step(dir = 1) {
  const y =
    s.a !== s.b ? (dir > 0 ? s.a : s.b) : years[(years.indexOf(s.a) + dir + years.length) % years.length]
  s.a = s.b = y
  render()
}
function choose() {
  const field = (k, l) =>
    `<label>${l}<select name="${k}">${years.map((y) => opt(y, y, s[k])).join('')}</select></label>`
  dialog.innerHTML = `<form><div class="heading"><h3 id="dateTitle">${t('Dönem seç', 'Choose period')}</h3>${btn('cancel', 'close', t('Kapat', 'Close'))}</div>
  <div class="year-grid">${btn('all', '', t('Tüm yıllar', 'All years'), t('Tüm yıllar', 'All years'))}${years.map((y) => `<button type="button" data-act="year:${y}" aria-pressed="${s.a === y && s.b === y}">${y}</button>`).join('')}</div>
  <div class="tools">${field('a', t('Başlangıç', 'From'))}${field('b', t('Bitiş', 'To'))}<button type="submit" class="solid">${t('Uygula', 'Apply')}</button></div></form>`
  dialog.setAttribute('aria-labelledby', 'dateTitle')
  dialog.querySelector('form').onsubmit = (e) => {
    e.preventDefault()
    const { a, b } = e.target.elements
    s.a = Math.min(+a.value, +b.value)
    s.b = Math.max(+a.value, +b.value)
    dialog.close()
    render()
  }
  dialog.showModal()
}
function menu(on) {
  $('#hamburger').setAttribute('aria-expanded', on)
  $('#nav').classList.toggle('shown', on)
}
function dropdown(on) {
  $('#analysis').setAttribute('aria-expanded', on)
}
function refocus(target) {
  if (target.isConnected || dialog.open) return
  const { act, select, city } = target.dataset
  const selector = act
    ? `[data-act="${act}"]`
    : select
      ? `[data-select="${select}"]`
      : city
        ? `#atlas [data-city="${city}"]`
        : null
  if (selector) $(selector)?.focus({ preventScroll: true })
}
async function action(e) {
  const target = e.target.closest('[data-act],[data-city]')
  if (!e.target.closest('.dropdown')) dropdown(false)
  if (!e.target.closest('#hamburger,.dropdown>button')) menu(false)
  if (!target) {
    if (!e.target.closest('.plot,#groups,#cityTrend')) hideTip()
    if (e.target.closest('a')) stop()
    return
  }
  const [id, value] = (target.dataset.act || '').split(':')
  if (id === 'menu') {
    const open = !$('#nav').classList.contains('shown')
    menu(open)
    if (open && e.detail === 0) $('#nav a').focus()
    return
  }
  if (id === 'analysis') return dropdown($('#analysis').getAttribute('aria-expanded') !== 'true')
  if (!ready) {
    if (id === 'tr' || id === 'en') {
      const url = new URL(location.href)
      url.searchParams.set('lang', id)
      location.assign(url)
    }
    return
  }
  const playing = s.playing
  if (id !== 'play' || playing) stop()
  if (dialog.open) dialog.close()
  if (id === 'cancel') return
  if (id === 'period') return choose()
  if (id === 'share') {
    const url = new URL(location.href)
    url.hash = value || active
    try {
      await navigator.clipboard.writeText(url.href)
      notice(t('Bağlantı kopyalandı.', 'Link copied.'))
    } catch {
      window.prompt(t('Bağlantıyı kopyalayın', 'Copy link'), url.href)
    }
    return
  }
  if (id === 'csv') return csv()
  if (id.startsWith('png-')) return exportChart(id.slice(4))
  if (['plus', 'minus', 'home'].includes(id)) return changeZoom(id)
  if (id === 'play') {
    if (!playing) {
      s.playing = true
      if (s.a !== s.b || s.b === years.at(-1)) s.b = s.a = years[0]
      render()
      clock = setInterval(() => {
        if (s.b === years.at(-1)) stop()
        else step()
      }, 1350)
    }
    refocus(target)
    return
  }
  if (id === 'next' || id === 'prev') {
    step(id === 'next' ? 1 : -1)
    refocus(target)
    return
  }
  let narrowed = false
  if (target.dataset.city) {
    s.city = target.dataset.city
    $('#results').innerHTML = ''
    $('#search').value = ''
  } else if (id === 'tr' || id === 'en') s.lang = id
  else if (id === 'year') s.a = s.b = +value
  else if (id === 'all') [s.a, s.b] = extent()
  else if (id === 'covered') {
    s.a = populationPeriod()[0]
    s.b = populationPeriod().at(-1)
  } else if (id === 'close') s.city = 'TR'
  else if (id === 'reset') {
    Object.assign(s, defaults())
    changeZoom('home')
  } else if (id === 'national') {
    s.city = 'TR'
    ;[s.a, s.b] = extent()
  } else if (id === 'local-age') {
    s.category = 'adult'
    s.group = 0
    ;[s.a, s.b] = extent()
  } else if (id === 'clear') {
    s.compare = []
    s.country = false
  } else if (id === 'remove') s.compare = s.compare.filter((c) => c !== value)
  else if (id === 'category') {
    s.category = value
    s.group = 0
    } else if (['mode', 'metric', 'kind'].includes(id)) {
    s[id] = value
    // A rate needs population for every year. With all years selected, fall back to the covered years.
    if (value === 'rate' && allTime() && summary().rate == null) {
      s.a = populationPeriod()[0]
      s.b = populationPeriod().at(-1)
      narrowed = true
    }
  } else return
  render(
    ['tr', 'en', 'reset'].includes(id),
    !narrowed && {
      mode: 'map',
      metric: 'compare',
      kind: 'years',
      category: 'demographics',
      clear: 'compare',
      remove: 'compare',
    }[id],
  )
  if (narrowed)
    notice(
  t('Oran için nüfus verisi olan döneme geçildi: ', 'Switched to the years with population data: ') + period(),
  )
  if (e.detail === 0) refocus(target)
  if (target.dataset.city) {
    hideTip()
    if (innerWidth <= 850) $('#detail').scrollIntoView({ block: 'nearest' })
  }
}
function error(err) {
  console.error(err)
  notice(t('İşlem tamamlanamadı. Lütfen tekrar deneyin.', 'Unable to complete this action. Please retry.'))
}
document.addEventListener('click', (e) => action(e).catch(error))
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    menu(false)
    dropdown(false)
    hideTip()
    stop()
  }
})
document.addEventListener('change', (e) => {
  const {
    value,
    dataset: { select },
  } = e.target
  if (!select) return
  stop()
  if (select === 'add') {
    if (!provinces.includes(value) || s.compare.includes(value) || s.compare.length >= 4) return
    s.compare.push(value)
  } else if (select === 'country') s.country = e.target.checked
  else if (select === 'group') s.group = +value
  else if (select === 'city') s.city = value
  render(false, ['add', 'country'].includes(select) ? 'compare' : select === 'group' ? 'demographics' : '')
  refocus(e.target)
})
window.addEventListener('hashchange', () => {
  jump()
  current()
})
window.addEventListener(
  'scroll',
  () => {
    hideTip()
    current()
  },
  { passive: true },
)
document.addEventListener('visibilitychange', () => {
  if (document.hidden) stop()
})
let resizeTimer,
  lastWidth = innerWidth
window.addEventListener('resize', () => {
  if (innerWidth === lastWidth) return
  lastWidth = innerWidth
  clearTimeout(resizeTimer)
  resizeTimer = setTimeout(() => {
    if (ready) render()
  }, 150)
})
document.documentElement.lang = s.lang
header()
help()
try {
  await load()
  $('#load').hidden = true
  render(true)
  ready = true
  await document.fonts.ready
  jump()
  current()
} catch (err) {
  console.error(err)
  $('#load').hidden = false
  $('#load').innerHTML =
    t(
      'Veriler yüklenemedi. Bağlantınızı kontrol edip sayfayı yenileyin.',
      'Data could not load. Check your connection and reload.',
    ) +
    ' <a href="./">' +
    t('Tekrar dene', 'Retry') +
    '</a>'
}
