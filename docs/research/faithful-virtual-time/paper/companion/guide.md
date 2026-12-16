# A field guide to virtual time

*Use the [offline experiments](companion.html) with [What a Virtual Clock Must Preserve](../article.md). A round on screen is a service epoch in the paper. Make a prediction before revealing each result.*

## Start with the action

Write the condition under which the action is required and the condition under which it is forbidden. Pick the last point at which the program can still stop it. Record the service that can occur before the program regains control. A test that never has to act can give a very cheap pass.

## Which package should I test?

Give the application a `Clock`. Keep `advance`, `suspend`, `resume` and `close` with the host. Choose a runtime entry point, then import `TestClock` from **that entry point with `/testing` appended**.

| Runtime import | What the application needs | What to predict |
|---|---|---|
| `@apackdev/clock` | Active delays and sleeps, including abortable sleeps | Does the callback run before the client inspects? |
| `@apackdev/clock/deadline-clock` | Also schedule against an observed wall target with `until` | Which wall reads can change order? |
| `@apackdev/clock/exact-clock` | Experimental exact duration arithmetic and wall targets | Can splitting an advance change the final endpoint? |

All three expose `now()` and `monotonic()`. An observed wall maximum may stay high after a rollback. Active time excludes explicit suspension. The exact profile can preserve a supplied duration without recovering information lost before the call. In particular `now() + delay` is computed by the caller before `until` sees the target. See the pinned [temporal contract](../../reproduction/vendor/docs/temporal-contract.md).

**Try the clock.** Open the [default exercise](companion.html#duration). Run the following commands from the top of the extracted folder with Node 24.16.0. The local harness loads the pinned TypeScript sources through the package exports.

~~~sh
node reproduction/clock/retry.mjs
node reproduction/clock/partition.mjs
~~~

The remaining examples use the same directory and Python 3.14.4. The counts describe prescribed runs. They give no probabilities for a host event loop.

## 1. Which zero did you throw away?

In [Will the retry run?](companion.html#retry) register wall expiry W with `until(1)` and retry R with `after(1)` before the disputed read. Hold active time at 2 and wall time at 3 in both service epochs. Begin with one slot per round and try both. Predict the first callback and whether retry ever runs. Keep the attempts fixed and change only the disputed read. Then try only the second opportunity. Locate the point at which cancellation could have helped.

**Check your reasoning.** Expiry projects to active zero. A real look at active 1 puts expiry at 1 with a newer ticket than retry. R wins. A stored answer leaves expiry at 0, so W wins. With split service W can take the sole remaining slot, or run in time for the client to cancel R. Even a client ignoring its read has changed the race by making it.

**Check for other reads.** In the serial model, registering a delay or cancelling a job makes no wall read. A public controller can read the wall while arranging its next wake. When delay registration triggers such a read, the new job is already in the queue. Test the order on either wall-capable profile.

* At both zeros ask for W at wall 1. Set the wall to 1 without moving active time. Add D with `after(0)` and await `advance(0)`. D has its ticket before the look promotes W, so DW runs. Insert `now()` immediately before adding D and WD runs.
* Start again at zero. Register D with `after(1)`, then W and R as above. Keep wall zero and cancel D at active 0 or 1. Each cancellation of this head polls the wall once. Move to active 2, wall 3, look and offer one wake. Cancelling at 0 gives W, cancelling at 1 gives R.

The [ordering controls](../../reproduction/clock/precision.mjs) hold readings fixed within each action. For the threshold test in §5 of the article compare **admitted active deadlines** with the old and new active boundaries. An unresolved wall target can lie numerically between them without changing any threshold.

Now restore the real read. Move the second opportunity before the inspection. Ask a different question. Can this driver reproduce a reference that skips first and might still retry? At its last chance the early driver has seen only the skip. To reproduce every verdict it needs one more disclosure. If you change **both** the read and the opportunity, WR before inspection also yields retry. No run in that configuration can begin with R.

~~~sh
python3 -B reproduction/theory/45/retry.py
~~~

[Controller comparison](../../reproduction/theory/45/retry.mjs) · [Predictions and receipts](../../reproduction/theory/45/retry.txt). In a numeric mask the low bit controls opportunity 1 and the next bit controls opportunity 2. A set bit means try. The calendar proof requires a wall look in every epoch. Before service it samples active and wall time at (1, 0) for the real read and repeats (0, 0) for the stored answer. This works here because no service or obligation intervenes. The screen starts counting at the first service epoch.

## 2. What did the punctual test prove?

Use [the duration exercise](companion.html#duration). Keep the unit readings and inspect after each of two steps. The default profile needs only `after` for both expiry at active 1 and retry at active 2. Run this as a Node ES module where `@apackdev/clock` is installed.

~~~js
import { TestClock } from "@apackdev/clock/testing"

const driver = new TestClock()
const log = []
try {
  driver.clock.after(1, () => log.push("E"))
  const cancel = driver.clock.after(2, () => log.push("R"))
  await driver.advance(1)
  if (log.includes("E")) cancel()
  await driver.advance(1)
  if (log.includes("R")) throw new Error("Expired retry")
  console.log(log.join(""))
} finally {
  driver.close()
}
~~~

**Prediction.** The program prints E. With a controlled provider instead of the ordinary driver, skip the first of three opportunities and take the remaining two. Compare 1, 1, 2 with 1, 2, 2. The second slot crosses the only inspection that can cancel R. Try to explain the failure using just one missed inspection.

**Check.** In the first placement E either runs early enough to cancel R or takes the last slot. In the second, E and R can both run after the inspection. E is allowed one epoch of delay. R retires before its own delay budget would bind. Of the eight masks on each placement only skipping everything is illegal. Only skip, try, try on the second placement produces a retry. After withdrawal each controller reports zero waiting jobs. A host turn already queued can still run idle.

The [standalone example](../../reproduction/clock/retry.mjs) includes both driver implementations and all masks. Compare its [expected output](../../reproduction/clock/duration.txt) with the separate source check. Each profile uses the same program. This isolates service from the wall look that selected the first letter in the opening exercise.

To restore a wall deadline, import `TestClock` from `@apackdev/clock/deadline-clock/testing` and register E with `until(1)` in place of `after(1)`. Keep both timelines equal from zero. The wall version and receipt give the same result. Suspension or a wall correction could separate these policies.

## 3. Which alternatives go together?

Play [Can you keep every answer open?](companion.html#choice). The program has changed. It unconditionally retires both first jobs after epoch 1. Four later jobs give the remaining four independent choices. The opponent uses the real read. You use the stored answer.

After the opponent starts 11, pause. With your second bit zero, is Z still attainable? With your second bit one, is Y? Write down the first reply you would change on learning its next bit.

**Answer.** Neither half keeps both entries. The opponent can demand whichever one you dropped, then demand the pair you lack and finally the missing letter. This adaptive demonstration produces a concrete input that defeats the replies you actually made. It does not require the reference clock to observe the simulator in deployment.

Try one round of preview. Select reference words 10110 and 11010 in turn. Copying all five bits gets the wrong answer both times. Skip the first slot. Before you reply in round 2, you already see the third reference bit. Look up the reference entry and choose a column of G that gives it. Use 00 for X, 01 for Y or 11 for Z. Play the first digit in round 2 and the second in round 3. Copy the last two bits.

~~~sh
python3 -B reproduction/theory/45A/zero.py
python3 -B reproduction/theory/45A/public45.py
~~~

The [wall experiment](../zero.md) holds every opportunity fixed. The [six-job control](../public45.md) uses only delays, unit readings and a moved opportunity. The screen uses the plain final choice. Both scripts also check a second rule reversing the final choice under a stated condition.

## 4. Can earlier service hurt?

Open [the programme guide](companion.html#c5). The click at epoch 5 must leave the guide visible. Details, confirmation and inline playback all satisfy this rule. In the three schedules below, the card reads **Live** at epoch 3. On this branch the click opens the full player unless a third callback enables inline playback. That callback needs active time 4. Active time stalls at 3 during epoch 4. A job that survives through the epoch after it becomes eligible must run by then.

| Slot epochs | Attempts | Prediction to check |
|---|---|---|
| 2, 3, 4, 5 | All | The click plays inline. |
| 2, 3, 4, 4 | All | The full player opens. |
| 2, 3, 4, 5 | First three | The full player opens. |

The last two changes each remove the only usable chance for the third job. Its service deadline at 6 falls after retirement at 5. A legal schedule can therefore fail the application.

Count a move by the sum of absolute changes to chronological slot epochs and a skip by the changed attempt bit at that rank. Keep idle opportunities in the ranking. Start with all reference slots tried. Write the cost as (attempt bits changed, total epochs moved). Moving costs $(0,1)$ and skipping costs $(1,0)$. Only $(0,0)$ is strictly cheaper than either in the coordinate order. It passes. Every other nonzero pair of nonnegative integer costs is at least as expensive in both coordinates as one of these two. These are all the minimal costs of exposing failure from this start. A production fix would need a separate requirement and check.

[Three archived schedules](../../reproduction/clock/c5.json). This case was selected after scoring.

## 5. What actually authorizes a send?

Use the real read and two split opportunities from the first exercise. Keep the callbacks inert. Now the application decides at the end. It requires a send if retry ran and observed expiry has never occurred.

~~~js
const peak = clock.now()
const send = delivered && peak < 1
~~~

Predict the decision with both slots attempted for wall samples 0, 0 and then for 0, 3. Try 3, 0. Which policy would require a different answer from 3, 3?

~~~sh
node reproduction/clock/authorize.mjs
~~~

**Answer.** Send only on the first tape. The [control](../../reproduction/clock/authorize.mjs) checks each bit against a rule computed from the supplied tape and schedule. It makes no network request. The [receipt](../../reproduction/clock/authorization.txt) shows three required sends per profile across the live schedules. A rule based on the present raw wall value would distinguish 3, 0 from 3, 3. The client observes the peak and cannot make that distinction. Decide which rule you own before implementing the guard.

## 6. When does a split change the result?

Run [partition.mjs](../../reproduction/clock/partition.mjs). This is ordinary `TestClock` service throughout. Set $g=2^{-52}$ ms. Register only `after(1 + 4*g, callback)` at zero. Predict how many times the callback runs under each partition. The pieces in every row sum to the same real value, $1+3g$. The program checks equality in integer units of $g/2$ to avoid rounding the verification sum.

| Awaited pieces | Default | Deadline | Exact |
|---|---|---|---|
| One, $1+3g$ | 0 | 0 | 0 |
| Two, $1$ then $3g$ | 0 | 0 | 0 |
| Three, $1$ then $3g/2$ twice | 1 | 1 | 0 |

The last two small additions round upward under the active-target policy. The first moves the driver from 1 to $1+2g$. The next reaches $1+4g$. The exact driver keeps the half-step internally and finishes one gap short. After the first small addition its monotonic reading rounds to the nearest even value, $1+2g$, while its wall reading rounds down to $1+g$. The [record](../../reproduction/clock/partition.txt) prints the binary64 bits of the elapsed reading and the waiting count before close. Changing to the exact driver would hide the difference if the application actually used a Number profile.

**Why this example is small.** With a fixed batch, inert callbacks, no intervening operations, successful steps from zero and sufficient capacity, two pieces with a representable exact sum cannot separate these endpoints. See the minimality proof for deadline and exact, the inverse calculation and later client actions. The proof uses no observation between steps. The first script below adds a wall target. The second computes the minimum number of pieces reaching the displayed target from the specified total.

~~~sh
node reproduction/clock/split.mjs
python3 -B reproduction/clock/split.py 3ff0000000000003 3ff0000000000004 3
~~~

**How long can a difference stay hidden?** On the deadline test driver let $d=2^{-1074}$ ms and $B=2^{53}d$. Schedule one callback after $2B+4d$. Compare one advance of $2B-2d$ with advances of $B,3d,d,B-6d$. Both display $2B-2d$ and leave the callback pending. One more step of $d$ takes both to $2B$. That step erases the difference. Restart from each original preparation and append $2d,d,d,d$ instead. Only the split preparation delivers the callback. The [control](../../reproduction/clock/precision.txt) reports offsets from $2B$ in ticks of $d$.

## 7. Can a late reply win?

Use the [request demonstration](../../reproduction/clock/request.mjs). The Experiment C client has a 100 ms timeout, a 50 ms backoff and at most two attempts. Measure time in active milliseconds from the first attempt.

In both delayed runs, withhold timer service until 110. At 110 offer the injected provider a wake and deliver the first reply, trying each order in turn. Await the first event and its promise reactions before starting the other. Hold time fixed during reactions. Offer service again at 150 and 160, even if early or idle. At 175 deliver a second reply only if a second attempt started. Predict the winning payload and its age in each run.

~~~sh
node reproduction/clock/request.mjs
node reproduction/clock/precision.mjs
~~~

**Timeout first.** The client cancels attempt 1 at 110. Backoff begins then. Attempt 2 starts at 160 and succeeds 15 active milliseconds later.

**Reply first.** The first reply settles the request at 110. Its reactions cancel the outstanding timeout. The client never makes attempt 2.

**Try two changes separately.** Calling `offer()` first without awaiting it lets the reply win in this provider. In the timeout-first run, offer service for the backoff only at 170. Attempt 2 then starts at 170 and the reply at 175 is only 5 ms old. See the additional controls.

The [seven scripts](../request.md) use a scripted transport, real promises and an `AbortSignal`. They include a stale reply during the second attempt, abort during backoff and suspension. New work and promise reactions put this client outside the fixed-batch theorem. Check its [traces](../../reproduction/clock/request.txt) as individual scenarios. The zero counts at settlement and at the final check cover only waiting jobs and tracked sleeps. A cancelled transport promise can still be pending.

**Where do the reactions fall?** At 110 let the wake return and deliver reply 1 before any promise reaction runs. The trace shows delivery before timeout, yet the timeout reaction was queued first. Attempt 2 wins. The monitor counts zero late replies because it saw the first delivery during flight. That count cannot tell you how many replies lost the race.

**What ended the wait?** Try aborting during the first attempt or during backoff. A caller's reason named `ClockClosedError` can make this sample client return `closed` even while the clock accepts new work. Check the actual closure event, the order of abort and closure, and the identity of the returned reason. The monitor rejects the spurious closure yet accepts a substituted reason for an ordinary abort. See the [event and abort controls](../request.md).

**Which time decides?** For a delivery limit, record when the payload arrived. For a use limit, measure time at authorization. Check the attempt identity in either case. The result’s `elapsedMs` covers the whole request through settlement. In the timeout-first run it is 175 ms, while the accepted reply is 15 ms old. A reply delivered at 99 and accepted at 110 satisfies only the first strict 100 ms limit if acceptance authorizes use. Equality fails. These small integer ages are exact. The extra rule judges an accepted payload without changing the retry policy. A remote send deadline would need evidence from beyond local delivery.

**Can the readings settle it?** Decide whether the rule uses public readings or the underlying active timeline. Even on the exact profile `monotonic()` rounds. The [boundary tests](../../reproduction/clock/precision.mjs) give identical request records for a reply just before 100 ms and one exactly at 100. Subtraction admits both. Another timely reply appears to be 100 ms old and would be rejected. Use a grid on which readings and differences are exact, or retain evidence precise enough to settle the comparison. If both answers remain possible, record the decision as unresolved. Refusing to act then can reject a timely reply.

## Bring it back to your test

1. Define the monitored action, success set and a case in which inaction is wrong.
2. Write down the actual clock calls, including ignored reads. Mark the instant the client can inspect, withdraw or commit.
3. Specify how time can move without service, what a slot does and what makes a schedule legal. If the reference has no legal schedule, resolve the model first.
4. Ask for a failing schedule or a reason all legal schedules pass. To transfer every virtual pass claim, cover all reference verdicts. For one application rule, check the omitted verdicts against that rule.
5. Require a common strategy only if the test must act before the reference finishes. Name the information it can see. Never infer the necessary lead from clock resolution alone.
