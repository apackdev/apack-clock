// python3 -B check-package.py --timeout-json supplies the pinned consumer.ts
// and an offline installation of @apackdev/clock. No network requests are sent.
import assert from 'node:assert/strict'
import { setImmediate as checkpoint } from 'node:timers/promises'
import { ClockController } from '@apackdev/clock'
import { TestClock } from '@apackdev/clock/testing'
import { ClockController as Deadline } from '@apackdev/clock/deadline-clock'
import { TestClock as DeadlineTest } from '@apackdev/clock/deadline-clock/testing'
import { ClockController as Exact } from '@apackdev/clock/exact-clock'
import { TestClock as ExactTest } from '@apackdev/clock/exact-clock/testing'
import { runReliableRequest, DEFAULT_POLICY, checkReferenceOracle } from './consumer.ts'

const standard = { Controller: ClockController, Driver: TestClock }
const origin = 10_000
const modes = ['punctual', 'wake-first', 'reply-first']
const controls = ['one-jump', 'same-turn']

// The application decides whether to use the coordinator's successful reply.
// Age is measured at delivery. These integer differences are exact.
export function accept({ age, value }) {
  return age < 100 ? value : null
}

export async function run(mode, profile = standard) {
  assert.ok(modes.includes(mode) || controls.includes(mode), 'Unknown schedule: ' + mode)
  const host = mode === 'punctual' || mode === 'one-jump' ? null : delayedHost(profile.Controller)
  const driver = host ? host.controller : new profile.Driver({ wall: origin })
  const { clock } = driver
  const events = []
  const replies = new Map()
  function record(event) {
    events.push({ ...event, activeMs: clock.monotonic(), wallMs: clock.now() })
  }
  const transport = {
    send(attempt) {
      const { promise, resolve } = Promise.withResolvers()
      replies.set(attempt, resolve)
      // A cancellation request cannot prevent a reply already in transit.
      return { attempt, promise, cancel() { record({ type: 'attempt_cancelled', attempt }) } }
    }
  }
  function deliver(attempt) {
    const value = 'payload-' + attempt
    record({ type: 'reply_delivered', attempt, value })
    replies.get(attempt)(value)
    return checkpoint() // Await this to let the promise reactions run.
  }

  try {
    const done = runReliableRequest(clock, transport, DEFAULT_POLICY, {
      signal: new AbortController().signal,
      onEvent: event => events.push(event)
    })
    if (mode === 'one-jump') {
      assert.equal(clock.monotonic(), 0)
      await driver.advance(110)
      await deliver(1)
    } else if (mode === 'punctual') {
      await driver.advance(100)
      await driver.advance(10)
      await deliver(1)
    } else if (mode === 'same-turn') {
      host.move(99)
      const reactions = deliver(1)
      host.move(110)
      await reactions
      assert.equal(await host.offer(), 'empty')
    } else {
      host.move(100)
      if (mode === 'wake-first') {
        host.move(110)
        assert.equal(await host.offer(), 'timer')
        await deliver(1)
      } else {
        host.move(110)
        await deliver(1)
        assert.equal(await host.offer(), 'empty')
      }
    }

    for (const time of [150, 160, 175]) {
      if (host) host.move(time)
      else await driver.advance(time - clock.monotonic())
      if (host && time !== 175) await host.offer()
      if (time === 175 && replies.has(2)) await deliver(2)
    }

    const end = events.at(-1)
    assert.equal(end.type, 'terminal')
    const outcome = await done
    assert.deepEqual(outcome, end.outcome)
    assert.equal(outcome.kind, 'succeeded')
    const report = checkReferenceOracle(events, DEFAULT_POLICY, driver.waiting())
    assert.ok(report.ok, report.violations.join('\n'))
    const { attempt, value } = outcome
    assert.equal(value, 'payload-' + attempt)
    const start = events.find(e => e.type === 'attempt_start' && e.attempt === attempt)
    const reply = events.find(e => e.type === 'reply_delivered' && e.attempt === attempt)
    const age = reply.activeMs - start.activeMs
    if (mode === 'reply-first' || mode === 'same-turn') {
      assert.deepEqual(outcome, { kind: 'succeeded', value: 'payload-1', attempt: 1, elapsedMs: 110 })
      assert.equal(reply.activeMs, mode === 'same-turn' ? 99 : 110)
      // The winning reply handler synchronously aborts the pending sleep.
      assert.deepEqual(host.cancelledAt, [110])
      assert.equal(end.activeMs, host.cancelledAt[0])
    } else {
      assert.equal(reply.activeMs, end.activeMs)
    }
    return { attempt, age, value, trace: events.map(describe).join(' ') }
  } finally {
    driver.close()
    if (host) await host.drain()
  }
}

// Move the time source independently of servicing the current wake request.
function delayedHost(Controller) {
  let active = 0, pending
  const cancelledAt = []
  function retain(kind, run) {
    assert.equal(pending, undefined)
    const request = { kind, run }
    pending = request
    return () => {
      if (pending !== request) return
      cancelledAt.push(active)
      pending = undefined
    }
  }
  const controller = new Controller({
    monotonic: () => active,
    wall: () => origin + active,
    timer(_ms, run) { return retain('timer', run) },
    turn(run) { retain('turn', run) }
  })
  async function offer() {
    await checkpoint()
    if (!pending) return 'empty'
    const request = pending
    pending = undefined
    request.run()
    await checkpoint()
    return request.kind
  }
  return {
    controller, offer, cancelledAt,
    move(time) { active = time },
    async drain() {
      if (pending?.kind === 'turn') await offer()
      assert.equal(pending, undefined)
    }
  }
}

function describe(event) {
  const labels = {
    attempt_start: 'start', attempt_timeout: 'timeout',
    attempt_cancelled: 'cancel', reply_delivered: 'reply'
  }
  let label = labels[event.type] + event.attempt
  if (event.type === 'retry_scheduled') label = 'backoff'
  if (event.type === 'terminal') label = event.outcome.kind
  return label + '@' + event.activeMs
}

// The opening test imposes a requirement on which attempt must win.
// The original client can succeed without meeting that requirement.
function expectRetry(result) {
  assert.equal(result.attempt, 2)
}

if (import.meta.main) {
  assert.deepEqual(DEFAULT_POLICY, { maxAttempts: 2, timeoutMs: 100, backoffMs: [50] })
  const results = {}
  const extra = {}
  for (const mode of [...modes, ...controls]) {
    const observation = await run(mode)
    assert.deepEqual(await run(mode, { Controller: Deadline, Driver: DeadlineTest }), observation)
    assert.deepEqual(await run(mode, { Controller: Exact, Driver: ExactTest }), observation)
    const group = modes.includes(mode) ? results : extra
    group[mode] = { ...observation, accepted: accept(observation) !== null }
  }
  expectRetry(results.punctual)
  expectRetry(extra['one-jump'])
  expectRetry(results['wake-first'])
  // The first reply won in both runs. Only the one delivered at 99 ms
  // should be accepted under the caller's strict arrival rule.
  for (const result of [results['reply-first'], extra['same-turn']]) {
    assert.throws(() => expectRetry(result), {
      code: 'ERR_ASSERTION', expected: 2, actual: 1
    })
  }
  assert.equal(results.punctual.age, 25)
  assert.equal(accept(results.punctual), 'payload-2')
  assert.equal(accept(results['wake-first']), 'payload-2')
  assert.equal(accept(results['reply-first']), null)
  assert.equal(accept({ age: 100, value: 'on the boundary' }), null)
  assert.deepEqual(extra['one-jump'], results.punctual)
  assert.equal(results['reply-first'].age, 110)
  assert.equal(extra['same-turn'].age, 99)
  assert.equal(accept(extra['same-turn']), 'payload-1')
  const output = process.argv.includes('--with-controls') ? { results, controls: extra } : results
  console.log(JSON.stringify(output, null, 2))
}
