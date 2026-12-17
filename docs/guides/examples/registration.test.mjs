// Deterministic regression for turn.mjs. Simulate a pause inside setTimeout.
// Keep real Promise jobs and dispatch each timer in a separate Node turn.
import test from 'node:test'
import assert from 'node:assert/strict'

for (const pause of [35, 120]) {
  test('timer registration delayed by ' + pause + ' ms', async t => {
    let now = 0
    const queue = []
    const ages = []
    t.mock.method(performance, 'now', () => now++)
    t.mock.method(globalThis, 'setTimeout', (run, ms) => {
      if (!queue.length) now += pause
      const timer = { run, armed: now, due: now + ms }
      queue.push(timer)
      queue.sort((a, b) => a.due - b.due)
      setImmediate(() => {
        const next = queue.shift()
        if (!next || next.cancelled) return
        now = Math.max(now, next.due)
        next.run()
      })
      return timer
    })
    t.mock.method(globalThis, 'clearTimeout', timer => {
      timer.cancelled = true
      ages.push(now - timer.armed)
    })

    const { default: result } = await import('./turn.mjs?pause=' + pause)
    assert.equal(result.scheduledStartMs, 0)
    assert.ok(result.armedMs >= pause)
    assert.equal(result.status, pause < 100 ? 'observed' : 'inconclusive')
    assert.equal(ages.length, 2)
    assert.ok(ages.every(age => age >= 100))
    assert.ok(result.events[1].ms >= result.armedMs + 100)
  })
}
