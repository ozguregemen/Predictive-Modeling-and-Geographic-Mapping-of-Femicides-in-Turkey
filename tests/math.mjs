// Node.js 22.12+; the production module is also used in the browser.
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
globalThis.location = { search: '?city=invalid&group=-1&compare=x,x&lang=xx' }
globalThis.fetch = async (path) => ({
  ok: true,
  json: async () => JSON.parse(await readFile(new URL('../docs/' + path, import.meta.url), 'utf8')),
})
const moduleData = await import('../docs/js/data.js')
await moduleData.load()
const { delta, rate, summary, years, state, cities, range, stats, provinces, distribution } = moduleData
assert.equal(state.lang, 'tr')
assert.equal(state.city, 'TR')
assert.deepEqual(state.compare, [])
assert.equal(delta(10, 0), null)
assert.equal(delta(10, null), null)
assert.equal(delta(null, 30), null)
assert.equal(delta(12, 10), 20)
assert.equal(delta(15, 20), -25)
assert.equal(delta(0, 5), -100)
assert.equal(rate(3, [200000, 100000]), 1)
assert.equal(rate(3, [200000, null]), null)
assert.equal(rate(0, [80000]), 0)
assert.equal(rate(8, [0]), null)
let count = 0
for (let i = 0; i < years.length; i++)
  for (let j = i; j < years.length; j++) {
    state.a = years[i]
    state.b = years[j]
    const add = (arr) => arr.slice(i, j + 1).reduce((total, n) => total + n, 0)
    assert.equal(range().length, j - i + 1)
    let mapped = 0
    for (const c of provinces) {
      const result = summary(c)
      assert.equal(result.n, add(cities[c].counts))
      assert.equal(result.average, result.n / (j - i + 1))
      const pop = cities[c].population
      if (pop.slice(i, j + 1).includes(null)) assert.equal(result.rate, null)
      else assert(Math.abs(result.rate - (result.n / add(pop)) * 1e5) < 1e-10)
      mapped += result.n
      count++
    }
    assert.equal(mapped + add(stats.unknown), summary().n)
    for (const name of Object.keys(stats.categories)) {
      state.category = name
      const d = distribution()
      if (d)
        assert.equal(
          d.reduce((a, b) => a + b, 0),
          summary().n,
        )
      else assert(stats.categories[name].annual.slice(i, j + 1).includes(null))
    }
  }
console.log('PASS', count, 'province-period combinations, rates, percentages and distributions')
