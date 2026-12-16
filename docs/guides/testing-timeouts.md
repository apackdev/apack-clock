# Can a 110 ms result beat a 100 ms timeout?

Your client starts a 100 ms timer when it sends a request. If the attempt times out, the client waits 50 ms and tries once more.
In your test, the first result becomes usable at 110 ms. The retry starts at 150 ms, and the second attempt succeeds at 175 ms.

That’s a good test of the backoff. Now suppose the product requirement is **accept a result only if it is less than 100 ms old**.
Does the same test cover that rule?

## Run the client three ways

From the root of this repository, with Node 24.16.0, run

```sh
node docs/guides/timeout-order.mjs
```

The [example](timeout-order.mjs) uses the current [Experiment C request coordinator](../technical-report/experiments/experiment-c/consumer.ts).
It imports the default clock and its matching test driver from this checkout. There’s no installation, server or real-time wait.

In every run, the first result becomes available to client code at 110 ms. If the client retries, its second result arrives at 175 ms.
Event times are in active milliseconds from the first send. We measure the age of each result from **its own** send.

| Schedule | First timeout handled | Retry starts | Result accepted | Age |
| --- | ---: | ---: | --- | ---: |
| Punctual test driver | 100 | 150 | Attempt 2 at 175 | 25 |
| Late wake, timeout first | 110 | 160 | Attempt 2 at 175 | 15 |
| Late wake, result first | — | — | Attempt 1 at 110 | 110 |

All three runs succeed. Only the last accepts a result past the proposed age limit.

## What changed at 110 ms?

The timeout becomes due at 100 ms. For it to win, the clock has to receive a wakeup and the client has to handle the
completed sleep. Those steps can take place later.

With `TestClock`, advancing to 110 ms visits the deadline at 100 ms along the way. The client gets to act on the timeout
before we supply the first result. In the two other runs we give `ClockController` [custom time sources](../../README.md#source-contracts-clocksources)
so we can move the clock reading to 110 ms while holding the wakeup back.

Now we can try both orders. In one run the timeout handler cancels the first attempt and starts the backoff.
In the other, the result handler finishes the attempt and cancels the pending sleep before the host delivers the wakeup.
The script lets the Promise reactions finish between those two events.

One way this can happen in a browser is for the response bytes to arrive at 90 ms, followed by 20 ms of synchronous parsing.
The code that finishes parsing can queue the result handler before the browser gets another turn to run the timer.
The test starts with the usable value at 110 ms. It makes no assumption about when the server sent the bytes.

## Pick the rule you mean

| If you care about… | Test this |
| --- | --- |
| Retry timing | Measure the backoff from the handled timeout. Check cancellation and ignore results from superseded attempts. |
| Age at delivery | Record the matching attempt’s start and the instant its usable result was delivered on the same timeline. Test 99, 100 and 110 ms. |
| Age at use | Check again just before committing the result. A value delivered at 99 ms could still be sitting in a queue at 110 ms. |

For the strict delivery rule, the check on these integer timestamps is `deliveredAt - attemptStartedAt < 100`.
Equality fails. The coordinator’s `elapsedMs` includes earlier attempts and backoff. In the timeout-first run that value is
175 ms even though the accepted result is only 15 ms old. Deciding what to do with a rejected result is a separate policy choice.

The example uses active time, which pauses during suspension. If your deadline must keep running while suspended,
first decide which wall-clock observation matters. See the [temporal contract](../temporal-contract.md) for the supported clocks,
rounding rules and delivery guarantees.

## Go further

* [What Your Fake Timers Aren’t Testing](../research/faithful-virtual-time/developer/output/pdf/what-your-fake-timers-arent-testing.pdf) follows the request from the test to the browser.
* [The pinned study](../research/faithful-virtual-time/paper/request.md) checks three profiles, the exact boundary and delayed acceptance.
  [Research notes](../research/README.md) explain which revision it uses.
