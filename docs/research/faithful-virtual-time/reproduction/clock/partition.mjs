// All durations are exactly representable multiples of 2^-53 milliseconds.
import assert from 'node:assert/strict'
import { TestClock as Duration } from '@apackdev/clock/testing'
import { TestClock as Deadline } from '@apackdev/clock/deadline-clock/testing'
import { TestClock as Exact } from '@apackdev/clock/exact-clock/testing'

const g = 2 ** -52
const total = 1 + 3 * g
const target = 1 + 4 * g
const plans = [[total], [1, 3 * g], [1, 1.5 * g, 1.5 * g]]

console.log('profile pieces elapsed.bits callbacks pending')
for (const [name, Driver] of [['default', Duration], ['deadline', Deadline], ['exact', Exact]]) {
  for (const steps of plans) {
    // Compute the requested sum without rounding a running Number total.
    const units = steps.reduce((s, h) => s + BigInt(h / (g / 2)), 0n)
    assert.equal(units, BigInt(total / (g / 2)))
    const driver = new Driver()
    try {
      const log = []
      driver.clock.after(target, () => { log.push('R') })
      for (const h of steps) await driver.advance(h)
      const crosses = Driver !== Exact && steps.length === 3
      assert.deepEqual(log, crosses ? ['R'] : [])
      assert.equal(driver.waiting(), crosses ? 0 : 1)
      assert.equal(driver.elapsed(), crosses ? target : total)
      assert.equal(driver.clock.monotonic(), driver.elapsed())
      const buf = Buffer.alloc(8)
      buf.writeDoubleBE(driver.elapsed())
      console.log(name, steps.length, buf.toString('hex'), log.join('') || '-', driver.waiting())
    } finally {
      driver.close()
    }
  }
}
