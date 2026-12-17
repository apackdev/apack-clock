// Run node retry.mjs in this folder to exercise this checkout.
import assert from 'node:assert/strict'
import { setImmediate } from 'node:timers/promises'
import { ClockController as Deadline } from '../../../src/deadline-clock/index.ts'
import { ClockController as Exact } from '../../../src/exact-clock/index.ts'

async function checkRetry(Controller, { mask, walls = [3, 3], cached = false, early = false }) {
  const host = makeHost(Controller)
  try {
    const { clock } = host
    const expiresAt = 1
    const log = [[], []]
    let round = 0
    const zero = clock.now()
    clock.until(expiresAt, () => log[round].push('W'))
    const cancelRetry = clock.after(1, () => log[round].push('R'))

    host.move(1, 0)
    const sample = cached ? zero : clock.now()
    assert.equal(sample, 0)

    const slots = early ? [mask, ''] : [...mask]
    for (const wall of walls) {
      host.move(2, wall)
      clock.now()
      for (const bit of slots[round]) {
        if (bit === '1') await host.offer()
      }
      if (round === 0 && log[0].includes('W')) cancelRetry()
      round++
    }

    const retryRan = log.flat().includes('R')
    const peak = clock.now()
    const send = retryRan && peak < expiresAt
    const trace = log.map(row => row.join('') || '-').join('/')
    return { trace, retryRan, peak, send }
  } finally {
    await host.close()
  }
}

// The host controls when to wake the controller. The controller picks the job.
function makeHost(Controller) {
  let active = 0, wall = 0, pending
  function retain(run) {
    assert.equal(pending, undefined)
    const request = { run }
    pending = request
    return () => {
      if (pending === request) pending = undefined
    }
  }
  const controller = new Controller({
    monotonic: () => active,
    wall: () => wall,
    timer(_ms, run) { return retain(run) },
    turn(run) { retain(run) }
  })
  return {
    clock: controller.clock,
    move(activeTime, wallTime) {
      assert.ok(activeTime >= active)
      active = activeTime
      wall = wallTime
    },
    async offer() {
      await setImmediate()
      const request = pending
      pending = undefined
      request?.run()
      await setImmediate()
    },
    async close() {
      controller.close()
      if (pending) await this.offer() // Drain an already requested turn.
      assert.equal(pending, undefined)
    }
  }
}

// Each bit is a chance to serve one wake. An offered wake may do nothing.
const masks = ['00', '10', '01', '11']
const layouts = {
  split: {},
  cached: { cached: true },
  early: { early: true },
  cachedEarly: { cached: true, early: true }
}
const samples = ['00', '03', '30', '33']

// A fresh read puts R first. With the cached zero, W goes first and the
// client can cancel R only if the check (/) comes before the next wake.
const expectedTraces = {
  split:       { '00': '-/-', '10': 'R/-', '01': '-/R', '11': 'R/W' },
  cached:      { '00': '-/-', '10': 'W/-', '01': '-/W', '11': 'W/-' },
  early:       { '00': '-/-', '10': 'R/-', '01': 'R/-', '11': 'RW/-' },
  cachedEarly: { '00': '-/-', '10': 'W/-', '01': 'W/-', '11': 'WR/-' }
}

async function measure(Controller) {
  const results = {}
  for (const [name, layout] of Object.entries(layouts)) {
    const row = results[name] = {}
    for (const mask of masks) {
      row[mask] = (await checkRetry(Controller, { mask, ...layout })).trace
    }
  }
  assert.deepEqual(results, expectedTraces)

  results.send = {}
  for (const pair of samples) {
    const walls = [...pair].map(Number)
    const row = results.send[pair] = {}
    for (const mask of masks) {
      const { retryRan, peak, send } = await checkRetry(Controller, { mask, walls })
      assert.equal(retryRan, mask !== '00')
      assert.equal(peak, Math.max(...walls))
      assert.equal(send, mask !== '00' && walls.every(wall => wall < 1))
      // Can the final send decision alone detect a cached reading?
      const changed = await checkRetry(Controller, { mask, walls, cached: true })
      assert.equal(changed.send, send)
      row[mask] = send
    }
  }
  return results
}

function printTable(title, rows, format = String) {
  const line = (label, cells) =>
    console.log(label.padEnd(18) + cells.map(cell => cell.padStart(7)).join(''))
  line(title, masks)
  for (const [label, row] of rows) line(label, masks.map(mask => format(row[mask])))
}

const results = await measure(Deadline)
assert.deepEqual(await measure(Exact), results)
if (process.argv.includes('--json')) {
  // Keep chronological columns even for keys that look like integer indices.
  console.log(JSON.stringify(results, [...Object.keys(results), ...masks, ...samples]))
} else {
  console.log('Expiring request · deadline and experimental exact agree')
  console.log('Read the two slots left to right. 0 skips a slot, 1 offers a wake.')
  console.log('Cached simulates reusing zero. Early puts both slots before the first check.')
  console.log('\nW = wall expiry, R = retry, / = first client check, - = no callback')
  printTable('Wall 3, 3', [
    ['Read, split', results.split], ['Cached, split', results.cached],
    ['Read, early', results.early], ['Cached, early', results.cachedEarly]
  ])
  console.log('\nSend at the final check? Real read, split slots. No network request.')
  const rows = samples.map(pair => [[...pair].join(', '), results.send[pair]])
  printTable('Wall samples', rows, send => send ? 'yes' : 'no')
}
