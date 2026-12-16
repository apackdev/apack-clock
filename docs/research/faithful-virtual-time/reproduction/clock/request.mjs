// Run from the archive root with Node 24. No network. The transport resolves
// real promises at scripted cuts, including after a cancellation request.
import assert from 'node:assert/strict'
import { setImmediate as checkpoint } from 'node:timers/promises'
import { TestClock as Default } from '@apackdev/clock/testing'
import { TestClock as Deadline } from '@apackdev/clock/deadline-clock/testing'
import { TestClock as Exact } from '@apackdev/clock/exact-clock/testing'
import { ClockController as DefaultRuntime } from '@apackdev/clock'
import { ClockController as DeadlineRuntime } from '@apackdev/clock/deadline-clock'
import { ClockController as ExactRuntime } from '@apackdev/clock/exact-clock'
import { runReliableRequest, DEFAULT_POLICY, checkReferenceOracle } from '../vendor/docs/technical-report/experiments/experiment-c/consumer.ts'
import { host } from './provider.mjs'

const profiles = [['default', Default, DefaultRuntime], ['deadline', Deadline, DeadlineRuntime], ['exact', Exact, ExactRuntime]]
const origin = 10_000
assert.deepEqual(DEFAULT_POLICY, {maxAttempts:2, timeoutMs:100, backoffMs:[50]})

// Expected events are specified independently of the consumer's trace monitor.
// In the paired 110-ms cases only the event ordering changes.
const scripts = {
  punctual:     ['start1@0 timeout1@100 cancel1@100 backoff@100 reply1@110 start2@150 reply2@175 succeeded@175', 2],
  injected100:  ['start1@0 timeout1@100 cancel1@100 backoff@100 reply1@110 start2@150 reply2@175 succeeded@175', 2],
  timeoutFirst: ['start1@0 timeout1@110 cancel1@110 backoff@110 reply1@110 start2@160 reply2@175 succeeded@175', 2],
  replyFirst:   ['start1@0 reply1@110 succeeded@110', 1],
  stale:        ['start1@0 timeout1@100 cancel1@100 backoff@100 start2@150 reply1@160 reply2@175 succeeded@175', 2],
  abort:        ['start1@0 timeout1@100 cancel1@100 backoff@100 abort@125 aborted@125', 0],
  suspension:   ['start1@0 reply1@80 succeeded@80', 1],
}
const names = {attempt_start:'start', attempt_timeout:'timeout', attempt_cancelled:'cancel', reply_delivered:'reply'}
function describe(e) {
  const event = e.type==='terminal' ? e.outcome.kind :
    e.type==='retry_scheduled' ? 'backoff' :
    e.type==='abort_signaled' ? 'abort' : names[e.type]+e.attempt
  return event+'@'+e.activeMs
}

async function run(Driver, Controller, mode) {
  const injected = ['injected100','timeoutFirst','replyFirst'].includes(mode)
  const provider = injected ? host(Controller) : null
  if (provider) provider.move(0,origin)
  const driver = provider ? provider.c : new Driver({wall:origin})
  const clock = driver.clock
  const trace = [], sleeps = [], pending = new Set(), attempts = new Map(), sends = []
  const caller = new AbortController()
  const emit = event => trace.push(event)
  const record = event => emit({...event,activeMs:clock.monotonic(),wallMs:clock.now()})
  const resources = () => [driver.waiting(),pending.size]
  const applicationClock = {
    now: () => clock.now(), monotonic: () => clock.monotonic(),
    after: (...args) => clock.after(...args),
    sleep(ms,options) {
      const p = clock.sleep(ms,options)
      sleeps.push(ms)
      pending.add(p)
      const release = () => pending.delete(p)
      p.then(release,release)
      return p
    }
  }
  const transport = {
    send(attempt) {
      assert.equal(attempt, attempts.size+1)
      sends.push([attempt,clock.monotonic()])
      const {promise,resolve} = Promise.withResolvers()
      attempts.set(attempt,resolve)
      return {attempt,promise,cancel() { record({type:'attempt_cancelled',attempt}) }}
    }
  }
  async function reply(attempt) {
    assert.ok(attempts.has(attempt))
    const value = 'payload-'+attempt
    record({type:'reply_delivered',attempt,value})
    attempts.get(attempt)(value)
    await checkpoint()
  }

  try {
    let atSettlement
    const done = runReliableRequest(applicationClock,transport,DEFAULT_POLICY,
      {signal:caller.signal,onEvent:emit}).then(outcome => {
        atSettlement=resources()
        return outcome
      })
    assert.deepEqual(resources(),[1,1])
    if (mode==='suspension') {
      await driver.advance(50)
      driver.suspend()
      await driver.advance(500)
      assert.deepEqual([clock.monotonic(),clock.now()],[50,10550])
      assert.deepEqual(resources(),[1,1])
      driver.resume()
      await driver.advance(30)
      await reply(1)
    } else if (mode==='abort') {
      await driver.advance(125)
      assert.deepEqual(resources(),[1,1])
      record({type:'abort_signaled',reason:'user-cancel'})
      caller.abort('user-cancel')
      await checkpoint()
      assert.deepEqual(resources(),[0,0])
      await driver.advance(100)
    } else {
      const timeOfReply = mode==='stale' ? 160 : 110
      for (const time of [100,110,150,160,175]) {
        if (provider) provider.move(time,origin+time)
        else await driver.advance(time-clock.monotonic())
        assert.deepEqual([clock.monotonic(),clock.now()],[time,origin+time])
        if ((mode==='injected100' && time===100) || (mode==='timeoutFirst' && time===110)) {
          assert.equal(await provider.offer(),'timer')
        }
        if (provider && (time===150 || time===160)) await provider.offer()
        if (time===timeOfReply) {
          await reply(1)
          if (mode==='replyFirst') {
            // The reaction cancelled the timer before this opportunity.
            assert.equal(await provider.offer(),'empty')
          }
        }
        if (time===175 && attempts.has(2)) await reply(2)
      }
    }
    assert.ok(atSettlement, 'request failed to settle by the final checkpoint')
    const outcome = await done
    const [expected,winner] = scripts[mode]
    const summary = trace.map(describe).join(' ')
    assert.equal(summary,expected)
    assert.deepEqual(trace.at(-1).outcome, outcome)
    assert.deepEqual(sends,trace.filter(e=>e.type==='attempt_start').map(e=>[e.attempt,e.activeMs]))
    for (const e of trace.filter(e=>e.type==='retry_scheduled')) assert.equal(e.delayMs,50)
    for (const e of trace) {
      assert.equal(e.wallMs,origin+e.activeMs+(mode==='suspension' && e.activeMs>50 ? 500 : 0))
    }
    assert.deepEqual(sleeps, winner===0 ? [100,50] : winner===1 ? [100] : [100,50,100])
    assert.deepEqual(outcome,winner
      ? {kind:'succeeded',value:'payload-'+winner,attempt:winner,elapsedMs:trace.at(-1).activeMs}
      : {kind:'aborted',attempts:1,reason:'user-cancel',elapsedMs:125})
    assert.deepEqual(atSettlement,[0,0])
    assert.deepEqual(resources(),[0,0])
    const report = checkReferenceOracle(trace,DEFAULT_POLICY,driver.waiting())
    assert.ok(report.ok,JSON.stringify(report.violations))
    assert.equal(report.summary.lateRepliesObserved,Number(winner===2))
    // Separate requirement: no accepted reply at or after its active timeout.
    const age = winner ? trace.find(e=>e.type==='reply_delivered' && e.attempt===winner).activeMs
      - sends[winner-1][1] : null
    assert.equal(age!==null && age>=100,mode==='replyFirst')
    if (mode==='stale') {
      const invalid=structuredClone(trace)
      invalid.at(-1).outcome.value='payload-1'
      assert.equal(checkReferenceOracle(invalid,DEFAULT_POLICY,0).ok,false)
    }
    return {trace,summary,sends,sleeps,age,atSettlement}
  } finally {
    if (provider) await provider.finish()
    else driver.close()
  }
}

for (const mode of Object.keys(scripts)) {
  const rows = []
  for (const [,Driver,Controller] of profiles) rows.push(await run(Driver,Controller,mode))
  for (const row of rows.slice(1)) assert.deepEqual(row,rows[0])
  console.log(mode, rows[0].summary, 'accepted-age',rows[0].age ?? 'none')
}
console.log('Three profiles, seven scripts each. All 21 passed the flight-state monitor.')
console.log('Strict active cutoff rejects replyFirst on all three profiles. Suspension case accepts at active 80, wall 10580.')
console.log('Zero waiting registrations and tracked sleeps at settlement and final check. Stale payload substitutions rejected.')
