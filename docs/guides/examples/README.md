# Try the races in JavaScript

Start with the [timeout guide](../testing-timeouts.md). To try the examples, open a checkout of
[apack-clock](https://github.com/apackdev/apack-clock) and run `cd docs/guides/examples` from its root.
Run the commands below from that directory with Node 24.16.0. They need no package installation or network connection.

| Run | What to look for |
| --- | --- |
| `node ../timeout-order.mjs` | The request coordinator can accept either attempt. Compare the result’s age at delivery with its age when the caller acts. |
| `node --test attempt.test.mjs` | Move time, deliver a result and wake the timer separately. Check both sides of the strict 100 ms deadline. |
| `node turn.mjs` | Synchronous work briefly blocks the event loop. The reply handler can cancel a due timer before its callback runs. A second timer stays armed for comparison. |
| `node --test registration.test.mjs` | Simulate a delay while registering the timer. The native example reports `inconclusive` when it cannot establish that the work spanned the deadline. |
| `node --test autosave.mjs` | Check the badge between saves. The final badge alone can hide a stale update. |
| `node log-order.mjs` | Merge two logs using one shared sequence number per event. Two invented runs illustrate the tie at 60 ms in the essay. The original input and command captures are omitted. |
| `node slots.mjs` | Move one wake opportunity past a cancellation check. Compare all three clock profiles. |
| `node retry.mjs` | Compare cached and fresh readings on the deadline and experimental exact clocks. Does the final send decision reveal what changed? |

## Following the essay

[The Race Your Test Never Ran](../../research/faithful-virtual-time/the-race-your-test-never-ran.pdf) describes
`timeout.mjs` from the original study. To run the same three schedules on the current client, use
`node ../timeout-order.mjs`. The [maintained example](../timeout-order.mjs) separates moving the clock,
waking it and letting the Promise handlers run.

| In the essay | In the maintained example | What happens |
| --- | --- | --- |
| `host.move(110)` | `host.moveTo(110)` | Change the clock reading without delivering a wakeup. |
| `await host.offer()` | `await host.service(100)` | Deliver the wakeup due at 100 ms, even if the clock now reads 110 ms. |
| `await deliver(1)` | `deliver(1)` followed by `await checkpoint()` | Resolve the first attempt and let its handlers run. |

In “One millisecond to spare”, the clock moves to 110 ms **between** `deliver(1)` and the checkpoint.
That lets the example distinguish when the value became usable from when the caller acted on it.

The examples import this checkout’s sources directly. The timeout example uses the default clock and the
[current coordinator](../../technical-report/experiments/experiment-c/consumer.ts), including the
[abort handling fix](https://github.com/apackdev/apack-clock/pull/36). The [research](../../research/README.md)
used [revision 47c1921](https://github.com/apackdev/apack-clock/tree/47c192152f040a6dedfd7d94dd865e4c47903510).
