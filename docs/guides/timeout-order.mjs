// From the repository root, run node docs/guides/timeout-order.mjs on Node 24.16.
// Import the current public entry points directly so no install or build is needed.
import assert from 'node:assert/strict'
import { setImmediate as checkpoint } from 'node:timers/promises'
import { ClockController } from '../../src/index.ts'
import { TestClock } from '../../src/testing.ts'
import { DEFAULT_POLICY, runReliableRequest } from '../technical-report/experiments/experiment-c/consumer.ts'

// The host can advance the readings without waking the controller.
// This example has one pending timer and no simultaneous due callbacks.
function delayedHost() {
  let time = 0
  let wake
  const controller = new ClockController({
    monotonic: () => time,
    wall: () => 10_000 + time,
    timer(ms, run) {
      assert.equal(wake, undefined)
      wake = { due: time + ms, run }
      const current = wake
      return () => { if (wake === current) wake = undefined }
    },
    turn(run) { setImmediate(run) },
  })
  return {
    controller,
    moveTo(ms) {
      assert.ok(ms >= time)
      time = ms
    },
    async service(expectedDue) {
      await checkpoint()
      assert.equal(wake?.due, expectedDue)
      if (!wake) return
      assert.ok(wake.due <= time)
      const { run } = wake
      wake = undefined
      run()
      await checkpoint()
    },
  }
}

async function simulate(schedule) {
  const host = schedule === 'punctual' ? null : delayedHost()
  const driver = host?.controller ?? new TestClock({ wall: 10_000 })
  const { clock } = driver
  const attempts = new Map()
  const cancelled = []
  const transport = {
    send(number) {
      const { promise, resolve } = Promise.withResolvers()
      attempts.set(number, { start: clock.monotonic(), resolve })
      // A cancelled request can still deliver a result. The client must ignore it.
      return { promise, cancel() { cancelled.push(number) } }
    },
  }
  async function reply(number) {
    const attempt = attempts.get(number)
    attempt.delivered = clock.monotonic()
    attempt.resolve('payload-' + number)
    await checkpoint()
  }

  try {
    const events = []
    const result = runReliableRequest(clock, transport, DEFAULT_POLICY, {
      onEvent: event => events.push(event),
    })
    if (host) host.moveTo(110)
    else await driver.advance(110) // Services the timer at 100 along the way.

    if (schedule === 'timeout first') await host.service(100)
    await reply(1)
    if (schedule === 'result first') await host.service(undefined) // Already cancelled.

    if (schedule === 'timeout first') {
      host.moveTo(160)
      await host.service(160)
    }
    if (schedule !== 'result first') {
      if (host) host.moveTo(175)
      else await driver.advance(65)
      await reply(2)
    }

    assert.equal(events.at(-1)?.type, 'terminal')
    const outcome = await result
    assert.equal(outcome.kind, 'succeeded')
    assert.equal(outcome.value, 'payload-' + outcome.attempt)
    assert.deepEqual(cancelled, schedule === 'result first' ? [] : [1])
    assert.equal(driver.waiting(), 0)
    const accepted = attempts.get(outcome.attempt)
    return [
      events.find(event => event.type === 'attempt_timeout')?.activeMs,
      attempts.get(2)?.start,
      outcome.attempt,
      accepted.delivered,
      accepted.delivered - accepted.start,
    ]
  } finally {
    driver.close()
  }
}

assert.deepEqual(DEFAULT_POLICY, { maxAttempts: 2, timeoutMs: 100, backoffMs: [50] })
console.log('schedule | timeout | retry | attempt | delivery | age (ms)')
for (const [schedule, expected] of [
  ['punctual', [100, 150, 2, 175, 25]],
  ['timeout first', [110, 160, 2, 175, 15]],
  ['result first', [undefined, undefined, 1, 110, 110]],
]) {
  const actual = await simulate(schedule)
  assert.deepEqual(actual, expected)
  console.log([schedule, ...actual.map(value => value ?? '—')].join(' | '))
}
