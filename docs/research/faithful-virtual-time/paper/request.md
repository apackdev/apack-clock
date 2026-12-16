# Can a 110 ms reply win a 100 ms timeout?

[Executable comparison](../reproduction/clock/request.mjs) · [Output](../reproduction/clock/request.txt) · [Boundary tests](../reproduction/clock/precision.mjs) · [Results](../reproduction/clock/precision.txt) · [Pinned consumer and monitor](../reproduction/vendor/docs/technical-report/experiments/experiment-c/consumer.ts) · [Injected provider](../reproduction/clock/provider.mjs)

**Yes, on an explicitly delayed schedule.** The request coordinator races a Promise against a timed sleep. A timer can be due while the attempt is still in flight. The application must decide whether it cares about winning that race or about the age of a reply.

## The two tests

Use the maintained Experiment C coordinator, `runReliableRequest`, unchanged. Its default policy permits two attempts. Each has a 100 ms sleep for its timeout and retry takes a 50 ms backoff. The client receives the four-method clock and a scripted transport. A caller supplies an `AbortSignal`. The harness owns the driver. The transport records each send and can resolve a Promise even after the client has requested cancellation.

1. Check the prescribed sequence of application events, returned payload, attempt, elapsed time or abort reason, and apply the retained trace monitor. The monitor can accept a reply delivered while that attempt is in flight. An elapsed duration alone does not signal a timeout.
2. Separately require that each accepted payload arrived **strictly less than 100 active milliseconds** after its attempt started. The send and reply readings and their differences are exact on these small integer inputs. This added rule judges the accepted result. It leaves the coordinator and its retry policy unchanged.

## Predict the winner

Use active zero and wall 10,000. Advance both by equal integer increments. At active 110 deliver the reply to attempt 1, even if cancelled. At 175 deliver the reply to attempt 2 if it started. Each reported time is in active milliseconds. On each injected schedule also offer service at 150 and 160, even if early or idle. The word “first” below includes running the corresponding Promise reactions before the competing event.

| Driver and initial offer | Timeout 1 | Attempt 2 starts | Accepted reply | Age at delivery |
|---|---|---|---|---|
| Awaited TestClock advances | 100 | 150 | 2 at 175 | 25 |
| Injected wake at 100 | 100 | 150 | 2 at 175 | 25 |
| At 110 offer service first | 110 | 160 | 2 at 175 | 15 |
| At 110 deliver reply first | None | Never | 1 at 110 | 110 |

The sample coordinates in these scripts are 0, 100, 110, 150, 160 and 175. The [provider contract](../reproduction/vendor/docs/temporal-contract.md) allows early and late wakes. The two 110 arms have the same service opportunities and the same input rule for replies. Only the order of the first opportunity and the first reply changes. The late timeout shifts the backoff. The reply-first reaction cancels the timer before the offer, which finds no current request. No transport request is sent over a network.

On all three profiles the four runs passed the retained monitor. Only the reply-first run violated the added age test. Success and a count of zero waiting jobs hide the distinction. In these runs the provider holds time fixed through each reaction.

## What must the caller timestamp?

For a delivery limit, retain the delivery timestamp and the start of that attempt on the same active timeline. For a use limit, measure age at authorization instead. Check the attempt identity. The result’s `elapsedMs` covers the whole request through settlement. In the timeout-first run it is 175 ms, while the accepted reply is 15 ms old. Both strict limits exclude equality. Also specify whether the rule compares public readings or exact active coordinates. The two computations can disagree. The changed schedules give four useful tests on every profile.

* Deliver at 99 and let time reach 110 before promise reactions run. If acceptance is the authorization point, delivery is timely and authorization is late. A fresh clock read alone cannot recover its arrival time.
* Deliver at 100 before timer service. The retained monitor accepts a reply at the exact boundary. The strict application rule rejects it.
* Keep the first timeout at 110 and offer the backoff wake only at 170. The second reply at 175 is now five milliseconds old.
* Start the asynchronous wake offer at 110 and resolve the first reply before awaiting dispatch. The provider yields before it checks for work. The reply can win even though the wake function was called first.

These separate observations did not enter the 21-run comparison. A controller with no waiting jobs can still have an idle host turn queued. A cancelled transport may also leave an unsettled promise. Test each resource at the boundary its contract names.

## Can identical records require opposite decisions?

Keep the same consumer and use the experimental exact controller. Its [duration contract](../reproduction/vendor/src/exact-clock/clock.ts) distinguishes the exact active coordinate used for eligibility from the nearest-even public reading. Let $u=2^{-46}$ ms. Start attempt 1 at active $64+u$. Suspend immediately, resume at raw monotonic time 128 and keep the wall at zero. Deliver the first reply before any timeout service. Hold the inputs fixed through the reactions.

| Quantity in ms | Early reply | Boundary reply |
|---|---|---|
| Raw monotonic sample | $228-2u$ | $228$ |
| Exact active age | $100-2u$ | $100$ |
| Exact active coordinate | $164-u$ | $164+u$ |
| Public reading at delivery | $164$ | $164$ |
| Difference of public readings | $100-u$ | $100-u$ |
| Strict rule on exact age | Accept | Reject |

The only active progress after the start is the interval since resumption. The spacing near 164 is $2u$. Both coordinates lie halfway between adjacent numbers, and 164 has the even significand in each tie. Both requests succeed and pass the trace monitor. The complete recorded events agree. Every function of these records gives the same answer twice, so none can implement the strict rule on exact age in both runs.

**A separate check of eligibility.** Repeat each input on another controller with a 100 ms callback in place of the client. Offer one wake at the reply coordinate. Only the boundary callback runs. For the reverse error, omit suspension, start at $2^{-48}$ and deliver at 100. Both endpoint readings are representable, but subtracting them rounds to 100. The exact age is smaller and the timer stays pending.

The [test](../reproduction/clock/precision.mjs) measures the raw interval in integer ticks of $2^{-48}$ ms by scaling each input before subtraction. Its three ages differ from the limit by $-8,0,-1$ ticks. This calculation uses the experimenter's raw inputs and suspension schedule. The consumer sees only the rounded readings. These three constructed runs and their three separate timers extend the seven integer scripts. They give no frequency estimate.

An exact rule needs evidence that resolves the boundary. One sufficient condition here is that both active coordinates and their difference be exactly representable. Otherwise a bound on the possible age can settle the comparison when every permitted age lies on the same side. If the bounds still allow both decisions, report the result as unresolved. A policy that declines to use uncertain replies may sacrifice timely ones.

## Controls

* Deliver the first reply at 160, after the second attempt started at 150. Only the second payload at 175 wins. As a negative control, substituting the stale payload in that terminal trace causes the retained monitor to reject it.
* Abort with a string reason at 125 while the backoff is pending. The returned reason agrees, waiting registrations and tracked sleeps fall to zero before advancing another 100 ms and no second attempt starts.
* Suspend at active 50, advance 500 while suspended and resume. A reply 30 active milliseconds later succeeds at active 80 and wall 10,580. The timeout follows active time.

These three controls use ordinary test drivers. Each of the seven scripts ran under the default, deadline and experimental exact profiles. The script checks full recorded event agreement between profiles per script and compares the start events to the transport's own observations. The observed number of waiting registrations and unsettled consumer sleeps was zero at the first observed settlement of every request and again at the final check before closing the driver. The sleep probe tracks reactions attached to the original Promises. These counts do not certify cleanup of all transport or host resources.

## What can the event order establish?

**A reply that loses without being counted late.** Offer the wake at 110. As soon as its callback returns, resolve the first reply before either promise reaction runs. The log places delivery before the timeout event. The sleep reaction is already queued and wins. Offer the backoff wake at 160 and deliver the second reply at 175. The second payload wins on all three profiles. The monitor counts zero late replies because the first delivery was recorded in flight. Substituting the stale payload still fails the monitor.

**Closure and caller intent.** In a separate comparison, leave the transport promise pending on cancellation. Act at 50 while the first attempt is in flight, or serve the timeout at 100 and act at 125 during backoff. At each cut and on each profile, try five instructions. When two instructions compete, both run before any promise reactions.

| Instructions at the chosen cut | Result | Monitor accepts | New registration succeeds |
|---|---|---|---|
| Abort with an ordinary reason object | Aborted | Yes | Yes |
| Abort with an object named `ClockClosedError` | Closed | No | Yes |
| Close the controller | Closed | Yes | No |
| Ordinary abort then close | Aborted | Yes | No |
| Close then ordinary abort | Closed | Yes | No |

The [sample client](../reproduction/vendor/docs/technical-report/experiments/experiment-c/consumer.ts) checks the error name before attributing rejection to the caller, both in flight and during backoff. A caller can supply the same name without closing the clock. This reproduces the known classification issue. When ordinary abort wins, the returned reason is the caller's object. Replacing that reason in a copy of the terminal trace still passes the monitor, consistent with the earlier substitution test. Check identity separately. Each of these 30 runs ended with zero waiting registrations and one unresolved transport promise by construction.

## Scope and replay

Use Node 24.16.0 from the top of the extracted folder.

~~~sh
node reproduction/clock/request.mjs | diff -u reproduction/clock/request.txt -
node reproduction/clock/precision.mjs | diff -u reproduction/clock/precision.txt -
~~~

This retrospective demonstration uses the reviewed checkout at `47c192152f040a6dedfd7d94dd865e4c47903510`. It is distinct from the original v3.5 archive and its 112 schedules. Both scripts import public implementations from the snapshot. The original comparison uses a forwarding clock for the sleep probe. Both use prescribed inputs and explicit turns. Neither depends on external repositories or timing measurements. The client creates work dynamically, races an external Promise and observes aborts. These actions lie outside the fixed-batch calendar proof.

The boundary checks also exercise the ordering and arithmetic examples in the [field guide](companion/guide.md). These are retrospective controls. The original 21 runs and the registered study scores are unchanged.
