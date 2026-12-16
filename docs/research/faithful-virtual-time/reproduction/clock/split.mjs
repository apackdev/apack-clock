// Isolate the effect of changing only the partition of one exact total.
import assert from 'node:assert/strict'
import {TestClock as D} from '@apackdev/clock/deadline-clock/testing'
import {TestClock as E} from '@apackdev/clock/exact-clock/testing'

const g = 2 ** -52
const T = 1 + 3*g
const cases = [
  ['single', [T]],
  ['two', [1, 3*g]],
  ['three', [1, 1.5*g, 1.5*g]]
]
function bits(x) {
  const b = Buffer.alloc(8)
  b.writeDoubleBE(x)
  return b.toString('hex')
}

console.log('driver partition elapsed.bits callbacks pending')
for (const [name,Clock] of [['deadline',D],['exact',E]]) {
  for (const [label,parts] of cases) {
    const t = new Clock()
    try {
      const out = []
      t.clock.until(1, () => {out.push('W')})
      t.clock.after(1+4*g, () => {out.push('R')})
      for (const part of parts) await t.advance(part)
      const extra = Clock === D && parts.length === 3
      const expected = extra ? T+g : T
      assert.equal(t.elapsed(),expected)
      assert.equal(t.clock.monotonic(),expected)
      assert.equal(t.clock.now(),expected)
      assert.equal(out.join(''),extra ? 'WR' : 'W')
      assert.equal(t.waiting(),extra ? 0 : 1)
      console.log(name,label,bits(t.elapsed()),out.join(''),t.waiting())
    } finally {
      t.close()
    }
  }
}
