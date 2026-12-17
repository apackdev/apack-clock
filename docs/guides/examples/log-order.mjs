// Two invented event sequences, each with four handlers starting at 60 ms.
// The handlers share a counter even though they write to separate logs.
import assert from 'node:assert/strict'

function recordRun(handlers) {
  const touches = []
  const timers = []
  let next = 0
  for (const kind of handlers) {
    const log = kind === 'timer' ? timers : touches
    log.push({ order: next++, kind, ms: 60 })
  }
  return { touches, timers }
}

const timerFirst = ['timer', 'move', 'move', 'lift']
const moveFirst = ['move', 'timer', 'move', 'lift']
const a = recordRun(timerFirst)
const b = recordRun(moveFirst)

// Even if each log preserves its own order, the timestamps leave a tie.
const byTime = rows => rows.map(({ kind, ms }) => ({ kind, ms }))
assert.deepEqual(byTime(a.touches), byTime(b.touches))
assert.deepEqual(byTime(a.timers), byTime(b.timers))
console.log('Both runs at 60 ms', byTime(a.touches), byTime(a.timers))

function replay({ touches, timers }) {
  const merged = [...touches, ...timers].sort((x, y) => x.order - y.order)
  return merged.map(event => event.kind)
}

assert.deepEqual(replay(a), timerFirst)
assert.deepEqual(replay(b), moveFirst)
console.log('Run A', replay(a).join(' → '))
console.log('Run B', replay(b).join(' → '))
