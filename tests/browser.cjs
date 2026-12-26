// Run with Playwright and a local preview. No outbound requests allowed.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const url = process.argv[2] || 'http://127.0.0.1:8765/'
const origin = new URL(url).origin
assert.ok(['127.0.0.1', 'localhost'].includes(new URL(url).hostname))
const out = path.join(__dirname, '../work/screens')
const cities = require('../docs/data/city-statistics.json')
const stats = require('../docs/data/statistics.json')
fs.mkdirSync(out, { recursive: true })
const sizes = [
  [1920, 1080],
  [1440, 900],
  [1366, 768],
  [1024, 768],
  [768, 1024],
  [390, 844],
  [360, 800],
]
const failures = []
async function screen(browser, width, height) {
  const context = await browser.newContext({
    viewport: { width, height },
    hasTouch: width <= 768,
    isMobile: width <= 768,
    reducedMotion: 'reduce',
    locale: 'tr-TR',
    permissions: ['clipboard-write', 'clipboard-read'],
  })
  await context.route('**/*', (r) =>
    r
      .request()
      .url()
      .startsWith(origin + '/')
      ? r.continue()
      : r.abort(),
  )
  const p = await context.newPage()
  p.setDefaultTimeout(5000)
  p.on('pageerror', (e) => failures.push(String(e)))
  p.on('console', (m) => {
    if (m.type() === 'error') failures.push(m.text())
  })
  p.on('requestfailed', (r) => failures.push(r.url()))
  p.on('response', (r) => {
    if (r.status() >= 400) failures.push(r.url())
  })
  const at = (q) => p.locator(q).first()
  const press = async (q) => (width <= 768 ? at(q).tap() : at(q).click())
  const act = (id) => press(`[data-act="${id}"]`)
  const shot = async (name, full = false) =>
    p.screenshot({ path: path.join(out, width + '-' + name + '.png'), fullPage: full })
  const load = async () => {
    await p.waitForSelector('#trendSvg')
    await p.evaluate(() => document.fonts.ready)
  }
  const check = async () => {
    const overflow = await p.evaluate(() => [
      document.documentElement.scrollWidth - innerWidth,
      ...[...document.querySelectorAll('button,h1,h2,dt,dd')]
        .filter(
          (el) =>
            el.getBoundingClientRect().width > 0 &&
            el.scrollWidth > el.clientWidth + 2 &&
            !el.closest('.ticks'),
        )
        .map((el) => el.outerHTML.slice(0, 90)),
    ])
    assert.deepEqual(overflow, [0])
    assert.equal(await p.locator('#atlas path[data-city]').count(), 81)
    assert.equal(
      await p
        .locator('a[href^="#"]')
        .evaluateAll((links) => links.filter((a) => !document.getElementById(a.hash.slice(1))).length),
      0,
    )
  }
  await p.goto(url)
  await load()
  await check()
  await shot('home')
  if ([1440, 390].includes(width)) await shot('page', true)
  if (width <= 1100) {
    await act('menu')
    assert(await at('#nav').isVisible())
    if (width === 390) await shot('menu')
    await press('nav a[href="#map"]')
    assert(!(await at('#nav').isVisible()))
  }
  await act('year:2024')
  assert.match(await at('#map-note').innerText(), /419/)
  assert.equal(await at('#map .date').innerText(), '2024')
  await act('mode:rate')
  assert.equal(await at('[data-act="mode:rate"]').getAttribute('aria-pressed'), 'true')
  assert.match(await at('.legend').innerText(), /nüfus/)
  assert.equal(await p.locator('#atlas path[fill="url(#hatch)"]').count(), 81)
  await act('covered')
  assert.equal(await p.locator('#atlas path[fill="url(#hatch)"]').count(), 0)
  await act('plus')
  assert.match(await at('#terrain').getAttribute('transform'), /scale\(1.5\)/)
  await act('minus')
  await act('home')
  await at('#search').fill('izmir')
  await press('#results button')
  assert.equal(await at('#detail h3').innerText(), 'İzmir')
  await act('period')
  await p.selectOption('dialog [name=a]', '2012')
  await p.selectOption('dialog [name=b]', '2015')
  await press('dialog button[type=submit]')
  const ref = cities['İzmir'],
    n = ref.counts.slice(4, 8).reduce((a, b) => a + b)
  const r = (n * 1e5) / ref.population.slice(4, 8).reduce((a, b) => a + b)
  assert.equal(await at('#detail strong').innerText(), String(n))
  assert.equal(
    await p.locator('#detail dd').nth(2).innerText(),
    r.toLocaleString('tr-TR', { minimumFractionDigits: 3, maximumFractionDigits: 3 }),
  )
  assert.equal(await p.locator('#trend .hit').count(), 4)
  await act('en')
  assert.match(await at('h1').innerText(), /Femicide/)
  assert.equal(await at('#detail h3').innerText(), 'İzmir')
  assert.match(await at('#detail p').innerText(), /2012–2015/)
  await check()
  if ([390, 1440].includes(width)) {
    await press('a.brand')
    await p.evaluate(() => document.querySelector('#map').scrollIntoView())
    await shot('map')
  }
  await act('kind:bar')
  await act('category:protection')
  await act('national')
  assert.match(await at('#bars').textContent(), /4,404/)
  await p.selectOption('#demographics select[data-select=group]', '1')
  await p.selectOption('[data-select=add]', 'Bursa')
  assert.equal(await p.locator('#compare tbody tr').count(), 5)
  assert.equal(await p.locator('[data-select=add]').count(), 0)
  await act('metric:rate')
  await check()
  await press('input[data-select=country]')
  assert.equal(await p.locator('#comparison .keys span').count(), 5)
  await act('share:compare')
  const share = await p.evaluate(() => navigator.clipboard.readText())
  assert.equal(new URL(share).searchParams.get('group'), '1')
  assert.equal(new URL(share).hash, '#compare')
  await p.goto(share)
  await p.reload()
  await load()
  assert.equal(await p.locator('#compare tbody tr').count(), 5)
  assert.equal(await at('#demographics [data-select=group]').inputValue(), '1')
  assert(await at('input[data-select=country]').isChecked())
  await act('clear')
  assert.equal(await p.locator('#compare tbody tr').count(), 0)
  await act('reset')
  await act('tr')
  if (width === 1440 || width === 390) {
    await act('play')
    await p.waitForTimeout(1550)
    await act('play')
    assert.equal(await at('#map .date').innerText(), '2009')
    await act('prev')
    assert.equal(await at('#map .date').innerText(), '2008')
    await act('next')
    await act('period')
    await act('all')
    await p.evaluate(() => document.querySelector('#map').scrollIntoView())
    const ankara = '#atlas [data-city="Ankara"]'
    if (width > 768) {
      await at(ankara).hover()
      assert.match(await at('#tip').innerText(), /278/)
      await at(ankara).focus()
      await p.keyboard.press('Enter')
    } else await at(ankara).tap()
    assert.equal(await at('#detail strong').innerText(), '278')
    await act('close')
    await press('#trend .hit')
    assert.match(await at('#tip').innerText(), /2008/)
    await act('reset')
    await press('#numeric summary')
    await p.waitForSelector('#agesSvg')
    for (const id of [
      'png-agesSvg',
      'csv',
      'png-atlas',
      'png-trendSvg',
      'png-comparisonSvg',
      'png-barsSvg',
      'png-groupsSvg',
    ]) {
      const [d] = await Promise.all([p.waitForEvent('download'), act(id)])
      const buffer = fs.readFileSync(await d.path())
      if (id === 'csv') {
        assert.equal(buffer.toString().split('\r\n').length, 1 + 83 * stats.years.length)
        assert(!buffer.toString().includes('Surname'))
      } else {
        assert.equal(buffer.toString('hex', 0, 8), '89504e470d0a1a0a')
        assert(buffer.length > 4000)
        if (width === 1440) fs.writeFileSync(path.join(out, id + '.png'), buffer)
      }
    }
  }
  if (width === 1440) {
    for (const category of Object.keys(stats.categories)) {
      await act('category:' + category)
      assert.equal(await p.locator('#bars g').count(), stats.categories[category].total.length)
    }
    await p.emulateMedia({ media: 'print' })
    await shot('print', true)
  }
  await context.close()
  console.log('PASS', width, height)
}
;(async () => {
  const browser = await chromium.launch({
    channel: process.env.BROWSER_CHANNEL || 'msedge',
    headless: true,
  })
  try {
    for (const [w, h] of sizes) {
      try {
        await screen(browser, w, h)
      } catch (e) {
        failures.push([w, String(e.stack).slice(0, 800)])
        console.error(w, e.message.slice(0, 400))
      }
    }
    const p = await browser.newPage()
    await p.route('**/statistics.json', (r) => r.fulfill({ status: 500, body: 'error' }))
    await p.goto(url + '?lang=en')
    await p.waitForSelector('#load a')
    assert.match(await p.locator('#load').innerText(), /Data could not load/)
    assert.equal(await p.locator('#help [href="tel:112"]').count(), 1)
    assert.deepEqual(failures, [])
    console.log('PASS error state and request checks')
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
