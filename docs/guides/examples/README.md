# Try the races in JavaScript

Start with the [timeout guide](../testing-timeouts.md). Then run these commands from this directory with Node 24.16.0.
No package installation or network connection is needed.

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

The examples that use apack-clock import this checkout’s sources directly. Where [the essay](../../research/faithful-virtual-time/the-race-your-test-never-ran.pdf)
refers to `timeout.mjs`, run [`../timeout-order.mjs`](../timeout-order.mjs) here. It uses the default clock and the
[current coordinator](../../technical-report/experiments/experiment-c/consumer.ts), including the
[abort handling fix](https://github.com/spankyed/apack-clock/pull/36). The [research](../../research/README.md)
used [revision 47c1921](https://github.com/spankyed/apack-clock/tree/47c192152f040a6dedfd7d94dd865e4c47903510).
