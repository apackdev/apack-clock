// Local decision only. No request is sent. Keep wall and active sources
// fixed within each epoch. Inspect the decision after the two service cuts.
import assert from 'node:assert/strict'
import {host, profiles} from './provider.mjs'

async function observe(C, walls, mask) {
  const h = host(C)
  const log = [], readings = [], waiting = []
  let cut = 0
  try {
    readings.push(h.clock.now())
    h.clock.until(1, () => log.push([cut, 'W']))
    const withdraw = h.clock.after(1, () => log.push([cut, 'R']))
    h.move(1, 0)
    assert.equal(h.clock.now(), 0)
    for (const wall of walls) {
      h.move(2, wall)
      readings.push(h.clock.now())
      if (mask & (1 << cut)) await h.offer()
      if (cut===0 && log.some(([,id])=>id==='W')) withdraw()
      waiting.push(h.c.waiting())
      ++cut
    }
    const delivered = log.some(([,id])=>id==='R')
    const peak = h.clock.now()
    const send = delivered && peak < 1
    return {log, readings, waiting, delivered, peak, send}
  } finally { await h.finish() }
}

// The requirement uses the supplied tape, independently of the returned peak.
// On these preparations R is first in both epochs, so any attempted mask gets R.
const cases = {live:[0,0], expired:[3,3], rollback:[3,0], late:[0,3]}
let all = []
for (const [profile,C] of profiles) {
  const records = {}
  for (const [label,walls] of Object.entries(cases)) {
    const rows = records[label] = []
    for (let mask=0;mask<4;++mask) {
      const r = await observe(C,walls,mask)
      const required = mask!==0 && walls.every(w=>w<1)
      assert.equal(r.delivered,mask!==0)
      assert.equal(r.peak,Math.max(...walls))
      assert.equal(r.send,required)
      rows.push(r)
    }
    const sends = rows.filter(r=>r.send).length
    console.log(profile,label,'delivery',rows.filter(r=>r.delivered).length,'authorized',sends,'of 4')
  }
  assert.deepEqual(records.expired,records.rollback)
  all.push(records)
}
assert.equal(all.length,2)
assert.deepEqual(all[0],all[1])
console.log('32 controlled executions. All suppressed would miss 3 live sends per profile.')
console.log('Expiry and rollback share all recorded client observations on each mask.')
