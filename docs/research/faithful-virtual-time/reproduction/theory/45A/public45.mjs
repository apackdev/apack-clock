// Two verdicts per execution are evaluated from the same terminal delivery log.
// The public controllers receive no predicted observations or game outcomes.
import assert from 'node:assert/strict'
import {host, profiles} from '../../clock/provider.mjs'

function verdict(log, flip) {
  const [m, b, i, j, k, l] = Array.from({length:6}, (_,t) => +log.includes(t))
  const tag = (m ? 'XXYZ' : 'XYXZ')[2*i+j]
  const pair = {X:['AB','AC'], Y:['AB','BC'], Z:['AC','BC']}[tag][k]
  return pair[l ^ (flip ? b : 0)]
}

async function run(Controller, missing, mask) {
  const h = host(Controller)
  const log = [], deliveries = [], waiting = []
  try {
    assert.equal(h.clock.now(),0)
    const cancel = Array.from({length:6}, (_,i) => h.clock.after(i+1, () => log.push(i)))
    let slot = 0
    for (let t=1; t<=6; ++t) {
      h.move(t,t)
      assert.equal(h.clock.now(),t)
      const start = log.length
      if (t !== missing) {
        if (mask & (1 << slot)) await h.offer()
        ++slot
      }
      deliveries.push(log.slice(start))
      cancel[t-1]()
      waiting.push(h.c.waiting())
    }
    assert.equal(slot,5)
    return {deliveries, waiting, plain:verdict(log,false), flip:verdict(log,true)}
  } finally { await h.finish() }
}

const records = {}
for (const [name,C] of profiles) {
  const rows = records[name] = {}
  for (const [side,missing] of [['reference',2],['virtual',1]]) {
    rows[side] = []
    for (let mask=0; mask<32; ++mask) rows[side].push(await run(C,missing,mask))
  }
}
console.log(JSON.stringify(records))
