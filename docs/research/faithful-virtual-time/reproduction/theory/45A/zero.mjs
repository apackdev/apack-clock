// Discard a real or a cached zero at active 1. The service slots are identical.
import assert from 'node:assert/strict'
import {host, profiles} from '../../clock/provider.mjs'

function decide(receipts, flip) {
  const [w,r,i,j,k,l] = Array.from({length:6},(_,b) => +receipts.includes(b))
  const entry = (r ? 'XXYZ' : 'XYXZ')[2*i+j]
  const choices = {X:'ABAC',Y:'ABBC',Z:'ACBC'}[entry]
  return choices[2*k+(l ^ (flip ? w : 0))]
}

async function run(C,read,mask) {
  const h = host(C)
  const log = [], deliveries = [], waiting = []
  try {
    const zero = h.clock.now()
    assert.equal(zero,0)
    const expiry = h.clock.until(1,() => log.push(0))
    const retry = h.clock.after(1,() => log.push(1))
    const stop = Array.from({length:4},(_,i) => h.clock.after(i+3,() => log.push(i+2)))
    h.move(1,0)
    const answer = read ? h.clock.now() : zero
    assert.equal(answer,0)
    const sampled = h.log.some(([kind,active]) => kind==='wall' && active===1)
    assert.equal(sampled,read)
    assert.equal(log.length,0)
    for (let t=1; t<=5; ++t) {
      h.move(t+1,3)
      assert.equal(h.clock.now(),3)
      const start = log.length
      if (mask & (1 << (t-1))) await h.offer()
      deliveries.push(log.slice(start))
      if (t===1) {
        expiry()
        retry()
      } else {
        stop[t-2]()
      }
      waiting.push(h.c.waiting())
    }
    return {answer,sampled,deliveries,waiting,plain:decide(log,false),flip:decide(log,true)}
  } finally { await h.finish() }
}

const records = {}
for (const [name,C] of profiles) {
  const rows = records[name] = {}
  for (const side of ['reference','virtual']) {
    rows[side] = []
    for (let mask=0; mask<32; ++mask) rows[side].push(await run(C,side==='reference',mask))
  }
}
console.log(JSON.stringify(records))
