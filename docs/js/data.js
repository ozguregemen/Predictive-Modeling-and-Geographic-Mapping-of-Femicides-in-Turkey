export const $ = (s) => document.querySelector(s)
const params = new URLSearchParams(location.search)
export const state = { lang: params.get('lang') === 'en' ? 'en' : 'tr', playing: false }
export const t = (tr, en) => (state.lang === 'tr' ? tr : en)
export const num = (v, d = 0) =>
  v == null || !Number.isFinite(v)
    ? '—'
    : v.toLocaleString(t('tr-TR', 'en-GB'), { maximumFractionDigits: d, minimumFractionDigits: d })
export const pct = (v) => (v == null ? '—' : t('%' + num(v, 1), num(v, 1) + '%'))
export const delta = (v, last) => (!last || v == null ? null : (100 * (v - last)) / last)
export const sum = (arr) => arr.reduce((s, n) => s + n, 0)
export const rate = (n, pop) => (!pop.length || pop.some((v) => !v) ? null : (n * 100000) / sum(pop))
export let stats, cities, provinces, geo, years
export const extent = () => [years[0], years.at(-1)]
export const period = (a = state.a, b = state.b) => (a === b ? String(a) : a + '–' + b)
export const allTime = () => period() === period(...extent())
export const range = (arr = years, a = state.a, b = state.b) =>
  arr.slice(years.indexOf(a), years.indexOf(b) + 1)
export const label = (c) => (c === 'TR' ? t('Türkiye', 'Türkiye') : c)
export const defaults = () => ({
  a: extent()[0],
  b: extent()[1],
  city: 'TR',
  mode: 'count',
  kind: 'line',
  category: 'age',
  compare: ['İstanbul', 'Ankara', 'İzmir'],
  metric: 'count',
  group: 0,
  country: false,
})
export const validCity = (c) => provinces.includes(c)
export async function load() {
  const get = async (f) => {
    const res = await fetch('./data/' + f + '.json')
    if (!res.ok) throw Error(f + ' ' + res.status)
    return res.json()
  }
  ;[stats, cities, geo] = await Promise.all(['statistics', 'city-statistics', 'turkey-map'].map(get))
  years = stats.years
  provinces = Object.keys(cities)
    .filter((c) => c !== 'TR')
    .sort((a, b) => a.localeCompare(b, 'tr'))
  if (
    provinces.length !== 81 ||
    geo.features.length !== 81 ||
    !years.length ||
    !cities.TR ||
    !geo.features.every((f) => validCity(f.properties.name))
  )
    throw Error('Data mismatch')
  Object.assign(state, defaults())
  for (const k of ['a', 'b']) if (years.includes(+params.get(k))) state[k] = +params.get(k)
  if (state.a > state.b) [state.a, state.b] = [state.b, state.a]
  for (const k of ['metric', 'mode']) if (params.get(k) === 'rate') state[k] = 'rate'
  if (params.get('kind') === 'bar') state.kind = 'bar'
  if (validCity(params.get('city'))) state.city = params.get('city')
  if (params.has('compare'))
    state.compare = [...new Set(params.get('compare').split(',').filter(validCity))].slice(0, 4)
  if (Object.hasOwn(stats.categories, params.get('category'))) state.category = params.get('category')
  state.country = params.get('country') === 'true'
  const group = Number(params.get('group'))
  if (Number.isInteger(group) && group >= 0 && group < stats.categories[state.category].total.length)
    state.group = group
}
export function updateUrl() {
  const p = new URLSearchParams()
  for (const [k, v] of Object.entries({ ...defaults(), lang: 'tr' }))
    if (String(state[k]) !== String(v)) p.set(k, state[k])
  history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : '') + location.hash)
}
export function summary(c = 'TR', a = state.a, b = state.b) {
  const { counts, population } = cities[c],
    n = sum(range(counts, a, b))
  return { n, average: n / (b - a + 1), rate: rate(n, range(population, a, b)) }
}
export const nationwideShare = (n) => (summary().n ? (100 * n) / summary().n : null)
export const populationPeriod = () => years.filter((_, i) => cities.TR.population[i])
export const noPop = () =>
  t(
    'Bu dönemin tüm yılları için nüfus verisi yok.',
    'Population data are missing for part or all of this period.',
  )
export function distribution() {
  const { total, annual } = stats.categories[state.category]
  if (state.city !== 'TR') return state.category === 'adult' && allTime() ? cities[state.city].adult : null
  if (allTime()) return total
  const sub = range(annual)
  return sub.includes(null) ? null : total.map((_, i) => sum(sub.map((r) => r[i])))
}
export const fold = (x) =>
  x
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replaceAll('ı', 'i')
    .trim()
