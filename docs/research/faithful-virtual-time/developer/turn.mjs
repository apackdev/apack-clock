// Run separately with node turn.mjs or import as a browser module.
// Native timers and Promises. No network. This deliberately blocks one turn
// to model synchronous work on a response whose bytes are already available.
async function observe(scheduledStartMs) {
  const events = []
  const reply = Promise.withResolvers()
  const deadlineMs = 100
  const start = performance.now()
  const elapsed = () => performance.now() - start
  const record = event => events.push({ event, ms: elapsed() })

  const timer = setTimeout(() => record('timeout'), deadlineMs)
  // Leave a second timer alone so we can see when its callback actually runs.
  const control = new Promise(resolve => setTimeout(() => {
    record('control')
    resolve()
  }, deadlineMs))

  const handled = reply.promise.then(() => {
    record('reply')
    clearTimeout(timer)
  })

  function processResponse() {
    record('start')
    // Stand in for decoding. Cap the work even if the clock stops advancing.
    for (let i = 0; i < 10_000_000 && elapsed() < 110; i++) {}
    record('resolve')
    reply.resolve()
    record('return') // Last synchronous step. The reply handler is still queued.
  }

  if (scheduledStartMs) setTimeout(processResponse, scheduledStartMs)
  else processResponse()
  await Promise.all([handled, control])
  return { deadlineMs, scheduledStartMs, events }
}

// Requesting a start at 90 ms doesn't guarantee it. If the host missed the
// window, try once more by starting the work in the turn that sets the timers.
let run = await observe(90)
if (run.events[0].event !== 'start' || run.events[0].ms >= run.deadlineMs) {
  run = await observe(0)
}
console.log(JSON.stringify(run))
const { events } = run
if (events[0].ms >= run.deadlineMs || events[1].ms < 110) {
  throw new Error('The measured processing interval did not span the deadline.')
}
if (events.map(e => e.event).join() !== 'start,resolve,return,reply,control') {
  throw new Error('Expected the reply handler to cancel the timeout before the control ran.')
}
export default run
