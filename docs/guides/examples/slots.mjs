// Run node slots.mjs in this folder to exercise this checkout.
// E = expiry, R = retry. Both delays use active time. No request is sent.
import assert from 'node:assert/strict'
import { setImmediate } from 'node:timers/promises'
import { ClockController } from '../../../src/index.ts'
import { TestClock } from '../../../src/testing.ts'
import { ClockController as Deadline } from '../../../src/deadline-clock/index.ts'
import { TestClock as DeadlineTest } from '../../../src/deadline-clock/testing.ts'
import { ClockController as Exact } from '../../../src/exact-clock/index.ts'
import { TestClock as ExactTest } from '../../../src/exact-clock/testing.ts'

// The application receives only the clock. The host calls each inspection
// after all the opportunities for that epoch, even when none were attempted.
function client(clock) {
  const log = []
  const cancelExpiry = clock.after(1, () => log.push('E'))
  const cancelRetry = clock.after(2, () => log.push('R'))
  return {
    log,
    inspect() { if (log.includes('E')) cancelRetry() },
    finish() {
      const retryRan = log.includes('R')
      cancelExpiry()
      cancelRetry()
      return retryRan
    }
  }
}

// Give a controller one held reading per epoch and a later turn per wake.
// A skipped slot leaves the live request intact. An idle attempt is harmless.
function prescribed(Controller, slots, mask) {
  let time = 0
  let pending
  function arm(run) {
    assert.equal(pending, undefined)
    const token = { run }
    pending = token
    return () => { if (pending === token) pending = undefined }
  }
  const driver = new Controller({
    monotonic: () => time,
    wall: () => time,
    timer: (_ms, run) => arm(run),
    turn: run => { arm(run) }
  })
  async function wake() {
    await setImmediate()
    const current = pending
    pending = undefined
    current?.run()
  }
  async function step(epoch) {
    time = epoch
    assert.equal(driver.clock.now(), time)
    for (const [rank, at] of slots.entries()) {
      if (at === epoch && (mask & (1 << rank))) await wake()
    }
  }
  return { driver, step, flush: wake }
}

async function observe({ driver, step, flush }) {
  const { clock } = driver
  try {
    assert.equal(clock.now(), 0)
    const app = client(clock)
    await step(1)
    const first = app.log.join('')
    app.inspect()
    assert.equal(driver.waiting(), first ? 0 : 2)
    await step(2)
    const second = app.log.slice(first.length).join('')
    const retryRan = app.finish()
    assert.equal(driver.waiting(), 0)
    assert.equal(retryRan, second.includes('R'))
    return (first || '-') + '/' + (second || '-')
  } finally {
    driver.close()
    if (flush) await flush() // a queued turn can outlive cancellation
  }
}

const profiles = [
  ['default', ClockController, TestClock],
  ['deadline', Deadline, DeadlineTest],
  ['exact', Exact, ExactTest]
]
for (const [name, Controller, Driver] of profiles) {
  const driver = new Driver()
  const punctual = await observe({
    driver,
    async step(epoch) {
      await driver.advance(1)
      assert.equal(driver.clock.now(), epoch)
    }
  })
  assert.equal(punctual, 'E/-')
  assert.equal(await observe(prescribed(Controller, [1, 2], 3)), punctual)
  console.log(name, 'two advances and fully served [1,2]', punctual)

  for (const slots of [[1, 1, 2], [1, 2, 2]]) {
    const traces = []
    for (let mask = 0; mask < 8; mask++) {
      // The low bit controls the first slot. A set bit means attempt.
      traces.push(await observe(prescribed(Controller, slots, mask)))
    }
    // Each job surviving to one epoch past eligibility must run by then.
    // E is owed by 2. R retires at 2, before its deadline at 3.
    const legal = traces.flatMap((trace, mask) => trace.includes('E') ? [mask] : [])
    assert.deepEqual(legal, [1, 2, 3, 4, 5, 6, 7])
    const failures = legal.filter(mask => traces[mask].includes('R'))
    assert.deepEqual(failures, slots[1] === 1 ? [] : [6])
    assert.deepEqual(traces, slots[1] === 1
      ? ['-/-', 'E/-', 'E/-', 'E/-', '-/E', 'E/-', 'E/-', 'E/-']
      : ['-/-', 'E/-', '-/E', 'E/-', '-/E', 'E/-', '-/ER', 'E/-'])
    console.log(name, JSON.stringify(slots), 'masks 0..7', ...traces)
  }
}
console.log('Seven legal masks per three-slot calendar. Only skip, try, try at [1,2,2] retries.')
