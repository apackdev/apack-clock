// Ordinary readers, one retained current request, and no synchronous wakes.
// No clock internals or scheduler test hooks. A skipped slot changes no source.
import assert from 'node:assert/strict'
import { setImmediate } from 'node:timers/promises'
import { ClockController as Duration } from '@apackdev/clock'
import { TestClock as TTest } from '@apackdev/clock/testing'
import { ClockController as Deadline } from '@apackdev/clock/deadline-clock'
import { ClockController as Exact } from '@apackdev/clock/exact-clock'
import { TestClock as DTest } from '@apackdev/clock/deadline-clock/testing'
import { TestClock as ETest } from '@apackdev/clock/exact-clock/testing'

export const profiles = [
  ['deadline',Deadline,DTest],
  ['exact',Exact,ETest]
]

export function applicable(jobs) {
  return jobs.every(([op])=>op==='after') ? [...profiles,['duration',Duration,TTest]] : profiles
}

export function host(Controller, customWall) {
  let active = 0, wall = 0, request
  const log = []
  function install(kind,run,ms) {
    assert.equal(request,undefined)
    const token = {kind,run}
    request = token
    log.push([kind,active,ms])
    return () => {
      if (request!==token) return
      request = undefined
      log.push(['cancel',active])
    }
  }
  const c = new Controller({
    monotonic() { return active },
    wall() {
      const sample = customWall ? customWall(wall) : wall
      log.push(['wall',active,sample])
      return sample
    },
    timer(ms,run) {
      assert.ok(Number.isInteger(ms) && ms>=1 && ms<=0x7fffffff)
      return install('timer',run,ms)
    },
    turn(run) { install('turn',run,0) }
  })
  async function offer(onReturn) {
    await setImmediate()
    const token = request
    if (!token) {
      log.push(['empty',active])
      return 'empty'
    }
    request = undefined
    log.push(['wake',active,token.kind])
    token.run()
    onReturn?.()
    await setImmediate()
    return token.kind
  }
  return {
    c, clock:c.clock, log, offer,
    get wake() { return request?.kind },
    move(a,w) {
      assert.ok(a>=active && Number.isFinite(a) && Number.isFinite(w))
      active=a
      wall=w
    },
    async finish() {
      c.close()
      if (request?.kind==='turn') await offer()
      assert.equal(request,undefined)
    }
  }
}
