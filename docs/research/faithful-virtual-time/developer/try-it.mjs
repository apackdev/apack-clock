function demo(at, out = console.log) {
  const t0 = performance.now()
  const ms = () => performance.now() - t0
  const log = e => out(e, Math.floor(ms()))
  setTimeout(() => log('timer'), 100)
  new Promise(done => setTimeout(() => {
    log('work')  // Simulate parsing.
    let limit = 1e7
    while (ms() < 110 && limit--) {}
    done('result')
  }, at)).then(log)
}
demo(90)
