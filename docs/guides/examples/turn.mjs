// Run separately with node turn.mjs or import as a browser module.
// Native timers and Promises. No network. This deliberately blocks one turn
// to model synchronous work on a response whose bytes are already available.
async function observe(scheduledStartMs) {
  const events = []
  const reply = Promise.withResolvers()
  const deadlineMs = 100
  const elapsed = () => performance.now() - start
  const record = event => events.push({ event, ms: elapsed() })

  // Registration can take time. The nominal deadline lies between 100 ms
  // and armedMs + 100 ms. Neither reading tells us when a task was enqueued.
  const start = performance.now()
  const timer = setTimeout(() => record('timeout'), deadlineMs)
  const armedMs = elapsed()
  const latest = armedMs + deadlineMs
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
    for (let i = 0; i < 10_000_000 && elapsed() < latest + 10; i++) {}
    record('resolve')
    reply.resolve()
    record('return') // Last synchronous step. The reply handler is still queued.
  }

  if (scheduledStartMs) setTimeout(processResponse, scheduledStartMs)
  else processResponse()
  await Promise.all([handled, control])

  // Missing the window is different from losing the cancellation after work
  // started first. Never retry or suppress a failure of the latter check.
  let status = 'inconclusive'
  if (events[0].event === 'start') {
    if (events.map(e => e.event).join() !== 'start,resolve,return,reply,control') {
      throw new Error('Expected the reply handler to cancel the timeout before the control ran.')
    }
    if (events[0].ms < deadlineMs && events[1].ms >= latest) status = 'observed'
  } else if (!scheduledStartMs || events[0].event !== 'timeout') {
    throw new Error('Unexpected order before synchronous work started.')
  }
  return { status, deadlineMs, armedMs, scheduledStartMs, events }
}

// If the host missed the window, try once in the turn that sets the timers.
// A second miss reports an inconclusive illustration, never an observed overlap.
let run = await observe(90)
if (run.status === 'inconclusive') run = await observe(0)
console.log(JSON.stringify(run))
export default run
