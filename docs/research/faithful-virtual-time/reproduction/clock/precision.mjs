// Boundary controls, separate from the seven integer scripts in request.mjs.
// The host sets every source value and wake. Use Node 24.16.0 from the archive root.
import assert from 'node:assert/strict'
import { ClockController as Default } from '@apackdev/clock'
import { ClockController as Deadline } from '@apackdev/clock/deadline-clock'
import { ClockController as Exact } from '@apackdev/clock/exact-clock'
import { TestClock as DeadlineTest } from '@apackdev/clock/deadline-clock/testing'
import { TestClock as ExactTest } from '@apackdev/clock/exact-clock/testing'
import { runReliableRequest, DEFAULT_POLICY, checkReferenceOracle } from '../vendor/docs/technical-report/experiments/experiment-c/consumer.ts'
import { host } from './provider.mjs'

assert.deepEqual(DEFAULT_POLICY, {maxAttempts:2, timeoutMs:100, backoffMs:[50]})

// Real promises. Cancellation logs an event but does not settle the transport.
function request(h) {
  const trace = [], replies = new Map(), caller = new AbortController()
  const emit = event => trace.push(event)
  const log = event => emit({...event,activeMs:h.clock.monotonic(),wallMs:h.clock.now()})
  const transport = {
    send(attempt) {
      const {promise,resolve} = Promise.withResolvers()
      replies.set(attempt,resolve)
      return {attempt,promise,cancel() { log({type:'attempt_cancelled',attempt}) }}
    }
  }
  const done = runReliableRequest(h.clock,transport,DEFAULT_POLICY,{signal:caller.signal,onEvent:emit})
  return {
    trace,done,replies,
    monitor: (events=trace) => checkReferenceOracle(events,DEFAULT_POLICY,h.c.waiting()),
    reply(attempt) {
      const value = 'payload-'+attempt
      assert(replies.has(attempt))
      log({type:'reply_delivered',attempt,value})
      replies.get(attempt)(value)
      replies.delete(attempt)
    },
    abort(reason) {
      log({type:'abort_signaled',reason:String(reason)})
      caller.abort(reason)
    },
    close() {
      log({type:'clock_closed'})
      h.c.close()
    }
  }
}

// Exact tick oracle for these inputs. Scaling is an exact power of two,
// followed by integer subtraction before any conversion back to Number.
const ticks = x => BigInt(x * 2**48)
const u = 2**-46
async function measure(name,start,resume,end) {
  const age = ticks(end)-ticks(resume)
  const due = age >= ticks(100)
  const wake = host(Exact), reply = host(Exact)
  try {
    let fired = false
    for (const h of [wake,reply]) h.move(start,0)
    wake.clock.after(100,()=>{ fired=true })
    const r = request(reply)
    for (const h of [wake,reply]) {
      if (resume!==start) {
        h.c.suspend()
        h.move(resume,0)
        h.c.resume()
      }
      h.move(end,0)
      assert.equal(h.c.waiting(),1)
    }
    const display = wake.clock.monotonic()
    assert.equal(display,reply.clock.monotonic())
    // The request sees its reply before the host services the timer.
    r.reply(1)
    const outcome = await r.done
    assert.deepEqual(outcome,{kind:'succeeded',value:'payload-1',attempt:1,elapsedMs:display-start})
    assert.deepEqual(r.trace.map(e=>e.type),['attempt_start','reply_delivered','terminal'])
    assert.deepEqual(r.trace.map(e=>e.activeMs),[start,display,display])
    assert.equal(reply.c.waiting(),0)
    assert(r.monitor().ok)
    // A second controller gets the same source values but now services a
    // separate 100 ms timer. Nothing can cancel that timer before this wake.
    assert(!fired)
    assert.equal(await wake.offer(),'timer')
    assert.equal(fired,due)
    assert.equal(wake.c.waiting(),Number(!due))
    console.log(name,'ticks from limit',String(age-ticks(100)),'public age',outcome.elapsedMs,
      'under 100 by subtraction',outcome.elapsedMs<100,'under 100 exactly',!due,'timer fired',fired)
    return {trace:r.trace,age,display}
  } finally {
    await wake.finish()
    await reply.finish()
  }
}

const early = await measure('early',64+u,128,228-2*u)
const boundary = await measure('boundary',64+u,128,228)
assert.deepEqual(early.trace,boundary.trace)
assert.equal(early.display,164)
assert.equal(early.trace[2].outcome.elapsedMs,100-u)
assert.equal(early.age,ticks(100)-ticks(2*u))
assert.equal(boundary.age,ticks(100))
console.log('Identical request traces',JSON.stringify(early.trace))
const short = await measure('no suspension',2**-48,2**-48,100)
assert.equal(short.trace[2].outcome.elapsedMs,100)
assert.equal(short.age,ticks(100)-1n)

// Wake before the reply, with no promise reactions between them.
async function competition(Controller) {
  const h = host(Controller)
  try {
    const r = request(h)
    h.move(110,110)
    assert.equal(await h.offer(()=>r.reply(1)),'timer')
    h.move(160,160)
    assert.equal(await h.offer(),'timer')
    h.move(175,175)
    r.reply(2)
    const outcome = await r.done
    assert.deepEqual(outcome,{kind:'succeeded',value:'payload-2',attempt:2,elapsedMs:175})
    assert.deepEqual(r.trace.map(e=>e.type),['attempt_start','reply_delivered','attempt_timeout',
      'attempt_cancelled','retry_scheduled','attempt_start','reply_delivered','terminal'])
    assert.deepEqual(r.trace.map(e=>e.activeMs),[0,110,110,110,110,160,175,175])
    const report = r.monitor()
    assert(report.ok)
    assert.equal(report.summary.lateRepliesObserved,0)
    const stale = structuredClone(r.trace)
    stale.at(-1).outcome.value = 'payload-1'
    assert(!r.monitor(stale).ok)
  } finally {
    await h.finish()
  }
}

// Hold time fixed between competing abort and closure events. Observe which
// rejected sleep won and whether the controller still accepts a new request.
async function cancellation(Controller,backoff,order) {
  const h = host(Controller)
  try {
    const r = request(h)
    if (backoff) {
      h.move(100,100)
      assert.equal(await h.offer(),'timer')
      assert.equal(r.trace.at(-1).type,'retry_scheduled')
    }
    const when = backoff ? 125 : 50
    h.move(when,when)
    const reason = order==='named' ? {name:'ClockClosedError'} : {name:'caller'}
    const closes = order.includes('close')
    for (const action of order.split(' ')) {
      if (action==='close') r.close()
      else r.abort(reason)
    }
    const outcome = await r.done
    const expected = order.startsWith('abort') ? 'aborted' : 'closed'
    assert.equal(outcome.kind,expected)
    assert.equal(outcome.attempts,1)
    assert.equal(outcome.elapsedMs,when)
    assert.equal(h.c.waiting(),0)
    assert.equal(r.replies.size,1)
    assert.equal(r.monitor().ok,order!=='named')
    if (expected==='aborted') {
      assert.equal(outcome.reason,reason)
      const replaced = structuredClone(r.trace)
      replaced.at(-1).outcome.reason = 'different'
      assert(r.monitor(replaced).ok)
    }
    if (closes) {
      assert.throws(()=>h.clock.after(1,()=>{}),{name:'ClockClosedError'})
    } else {
      const cancel = h.clock.after(1,()=>{})
      assert.equal(h.c.waiting(),1)
      cancel()
    }
    return outcome.kind
  } finally {
    await h.finish()
  }
}

const orders = ['abort','named','close','abort close','close abort']
for (const [name,C] of [['default',Default],['deadline',Deadline],['exact',Exact]]) {
  await competition(C)
  console.log(name,'wake then reply before reactions, winner 2, late count 0, stale substitution rejected')
  for (const backoff of [false,true]) {
    const results = []
    for (const order of orders) results.push(await cancellation(C,backoff,order))
    console.log(name,backoff?'backoff':'flight','abort | named | close | abort then close | close then abort',results.join(' | '))
  }
}
console.log('Named reason with open controller misclassified and rejected by monitor. Substituted ordinary reason accepted.')
console.log('All cancellation cases left zero waiting, one pending transport. Only actual closure refused new work.')

// The implicit look follows insertion. Cancelling the head can trigger a look too.
for (const [name,C,T] of [['deadline',Deadline,DeadlineTest],['exact',Exact,ExactTest]]) {
  const orders = [], winners = []
  for (const prelook of [false,true]) {
    const d = new T(), log = []
    try {
      d.clock.until(1,()=>log.push('W'))
      d.setWall(1)
      if (prelook) d.clock.now()
      d.clock.after(0,()=>log.push('D'))
      await d.advance(0)
      orders.push(log.join(''))
    } finally {
      d.close()
    }
  }
  for (const at of [0,1]) {
    const h = host(C), log = []
    try {
      const cancel = h.clock.after(1,()=>log.push('D'))
      h.clock.until(1,()=>log.push('W'))
      h.clock.after(1,()=>log.push('R'))
      h.move(at,0)
      const n = h.log.length
      cancel()
      assert.deepEqual(h.log.slice(n).filter(row=>row[0]==='wall'),[['wall',at,0]])
      h.move(2,3)
      h.clock.now()
      await h.offer()
      winners.push(log.join(''))
    } finally {
      await h.finish()
    }
  }
  assert.deepEqual(orders,['DW','WD'])
  assert.deepEqual(winners,['W','R'])
  console.log(name,'implicit vs explicit first look',orders.join('/'),'first after cancelling at 0 vs 1',winners.join('/'))
}

// A one-tick extension can erase a hidden difference. A longer one exposes it.
const d = Number.MIN_VALUE, b = 2**53*d
for (const suffix of [[d],[2*d,d,d,d]]) {
  const reports = []
  for (const steps of [[2*b-2*d],[b,3*d,d,b-6*d]]) {
    const driver = new DeadlineTest()
    let delivered = false
    try {
      driver.clock.after(2*b+4*d,()=>{delivered=true})
      for (const step of steps) await driver.advance(step)
      assert.equal(driver.elapsed(),2*b-2*d)
      assert(!delivered)
      for (const step of suffix) await driver.advance(step)
      reports.push([(driver.elapsed()-2*b)/d,delivered])
    } finally {
      driver.close()
    }
  }
  assert.deepEqual(reports,suffix.length===1 ? [[0,false],[0,false]] : [[0,false],[4,true]])
  console.log('deadline suffix in least ticks',suffix.map(x=>x/d).join(','),'offsets and deliveries',JSON.stringify(reports))
}
