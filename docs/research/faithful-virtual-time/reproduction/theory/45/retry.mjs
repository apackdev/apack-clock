// Editorial cross-check on the two public controllers. No prediction data as input.
import assert from 'node:assert/strict'
import {host,profiles} from '../../clock/provider.mjs'

async function run(C,probe,early,mask) {
  const h = host(C)
  const trace = [[],[]]
  let cut = 0
  try {
    const zero = h.clock.now()
    h.clock.until(1,()=>trace[cut].push('W'))
    const cancel = h.clock.after(1,()=>trace[cut].push('R'))
    h.move(1,0)
    if (probe==='active') assert.equal(h.clock.monotonic(),1)
    // A hypothetical wrapper changes just this read. The client drops the result.
    if (probe==='cached' || probe==='read') {
      const answer = probe==='read' ? h.clock.now() : zero
      assert.equal(answer,0)
    }
    const look = h.log.some(([kind,active])=>kind==='wall' && active===1)
    assert.equal(look,probe==='read')
    h.move(2,3)
    assert.equal(h.clock.now(),3)
    if (mask&1) await h.offer()
    if (early && (mask&2)) await h.offer()
    const expired = trace[0].includes('W')
    if (expired) cancel()
    cut=1
    assert.equal(h.clock.now(),3)
    if (!early && (mask&2)) await h.offer()
    const retry = trace.flat().includes('R')
    return {probe,early,mask,trace,expired,retry}
  } finally { await h.finish() }
}

const out = {}
for (const [name,C] of profiles) {
  const rows = out[name]=[]
  for (const probe of ['omit','active','cached','read'])
    for (const early of [false,true])
      for (let mask=0;mask<4;mask++)
        rows.push(await run(C,probe,early,mask))
}
console.log(JSON.stringify(out))
