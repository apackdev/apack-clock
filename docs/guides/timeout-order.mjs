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

async function simulate(schedule, firstDelivery = 110) {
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
      return { attempt: number, promise, cancel() { cancelled.push(number) } }
    },
  }
  function deliver(number) {
    const attempt = attempts.get(number)
    attempt.delivered = clock.monotonic()
    attempt.resolve('payload-' + number)
  }

  try {
    const events = []
    const result = runReliableRequest(clock, transport, DEFAULT_POLICY, {
      onEvent: event => events.push(event),
    })
    if (host) host.moveTo(firstDelivery)
    else await driver.advance(firstDelivery) // Services the timer at 100 along the way.

    if (schedule === 'timeout first') await host.service(100)
    deliver(1)
    // Resolving the Promise queues a reaction. Move the reading before yielding to it.
    if (schedule === 'result first') host.moveTo(110)
    await checkpoint()
    if (schedule === 'result first') await host.service(undefined) // Already cancelled.

    if (schedule === 'timeout first') {
      host.moveTo(160)
      await host.service(160)
    }
    if (schedule !== 'result first') {
      if (host) host.moveTo(175)
      else await driver.advance(65)
      deliver(2)
      await checkpoint()
    }

    assert.equal(events.at(-1)?.type, 'terminal')
    const outcome = await result
    assert.equal(outcome.kind, 'succeeded')
    assert.equal(outcome.value, 'payload-' + outcome.attempt)
    assert.deepEqual(cancelled, schedule === 'result first' ? [] : [1])
    assert.equal(attempts.size, outcome.attempt)
    assert.equal(driver.waiting(), 0)
    const accepted = attempts.get(outcome.attempt)
    return {
      timeout: events.find(event => event.type === 'attempt_timeout')?.activeMs,
      retry: attempts.get(2)?.start,
      outcome,
      deliveredAt: accepted.delivered,
      ageAtDelivery: accepted.delivered - accepted.start,
      ageAtUse: clock.monotonic() - accepted.start,
    }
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
  const { timeout, retry, outcome, deliveredAt, ageAtDelivery } = await simulate(schedule)
  const actual = [timeout, retry, outcome.attempt, deliveredAt, ageAtDelivery]
  assert.deepEqual(actual, expected)
  console.log([schedule, ...actual.map(value => value ?? '—')].join(' | '))
}

// Identical return values can conceal opposite answers to a delivery deadline.
console.log('delivery | use | timely at delivery? | timely at use?')
for (const [readyAt, expected] of [[99, true], [100, false], [110, false]]) {
  const { outcome, ageAtDelivery, ageAtUse } = await simulate('result first', readyAt)
  assert.deepEqual(outcome, { kind: 'succeeded', value: 'payload-1', attempt: 1, elapsedMs: 110 })
  assert.equal(ageAtDelivery, readyAt)
  assert.equal(ageAtUse, 110)
  const timelyAtDelivery = ageAtDelivery < DEFAULT_POLICY.timeoutMs
  const timelyAtUse = ageAtUse < DEFAULT_POLICY.timeoutMs
  assert.equal(timelyAtDelivery, expected)
  assert.equal(timelyAtUse, false)
  console.log([ageAtDelivery, ageAtUse, timelyAtDelivery, timelyAtUse].join(' | '))
}
