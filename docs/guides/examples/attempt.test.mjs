// node --test attempt.test.mjs
// One attempt only. You drive delivery, timer service and active time separately.
// For the request coordinator, retries and cleanup, run node ../timeout-order.mjs.
import test from 'node:test'
import assert from 'node:assert/strict'

function ask() {
  let now = 0
  const start = now
  const reply = Promise.withResolvers()
  const timeout = Promise.withResolvers()

  const done = Promise.race([reply.promise, timeout.promise]).then(result => {
    if (result === null) return { winner: 'timer' }
    return {
      winner: 'reply',
      atDelivery: result.delivered - start,
      atUse: now - start
    }
  })

  return {
    done,
    move(time) {
      assert.ok(Number.isSafeInteger(time) && time >= now)
      now = time
    },
    deliver() { reply.resolve({ delivered: now }) },
    wake() {
      assert.ok(now - start >= 100)
      timeout.resolve(null)
    }
  }
}

test('a punctual timer wins at 100', async () => {
  const q = ask()
  q.move(100)
  q.wake()
  assert.deepEqual(await q.done, { winner: 'timer' })
  q.move(110)
  q.deliver()
})

test('the timer is due at 110 but the reply can still win', async () => {
  const q = ask()
  q.move(110)
  q.deliver()
  const result = await q.done
  q.wake()
  assert.equal(result.winner, 'reply')
  assert.equal(result.atDelivery < 100, false)
})

test('same timestamp, reverse the order', async () => {
  const q = ask()
  q.move(110)
  q.wake()
  q.deliver()
  assert.deepEqual(await q.done, { winner: 'timer' })
})

test('a reply at exactly 100 fails the strict delivery rule', async () => {
  const q = ask()
  q.move(100)
  q.deliver()
  const result = await q.done
  assert.equal(result.winner, 'reply')
  assert.equal(result.atDelivery < 100, false)
})

test('the reply arrives at 99, its handler runs at 110', async () => {
  const q = ask()
  q.move(99)
  q.deliver()
  q.move(110) // No await yet. The handler has not run.
  const result = await q.done
  assert.deepEqual(result, { winner: 'reply', atDelivery: 99, atUse: 110 })
  assert.equal(result.atDelivery < 100, true)
  assert.equal(result.atUse < 100, false)
})
