const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const url = process.argv[2] || 'http://127.0.0.1:8765/'
assert(['localhost', '127.0.0.1'].includes(new URL(url).hostname))
const axe = process.env.AXE_FILE || require.resolve('axe-core/axe.min.js')
;(async () => {
  const b = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || 'msedge' })
  try {
    const failures = []
    for (const [width, height] of [
      [1440, 900],
      [360, 800],
    ]) {
      const p = await b.newPage({ viewport: { width, height } })
      await p.goto(url)
      await p.waitForSelector('#trendSvg')
      await p.addScriptTag({ path: axe })
      for (const q of ['', '[data-act="mode:rate"]', '#map .date']) {
        if (q) await p.click(q)
        const results = await p.evaluate(async () => {
          const r = await axe.run(document, {
            runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] },
          })
          return r.violations.map((o) => [
            o.id,
            o.nodes.length,
            o.nodes.slice(0, 2).map((n) => [n.target, n.failureSummary]),
          ])
        })
        if (results.length) failures.push([width, q, results])
        console.log(width, q || 'initial', results.length)
      }
      await p.close()
    }
    assert.deepEqual(failures, [])
  } finally {
    await b.close()
  }
})().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
