# What makes virtual time faithful?

Your client starts a 100 ms timer. The response takes 90 ms to download and another 20 ms to parse.
Your test retries the request. Could the same client accept the first result in the browser?

**[Run the request three ways](../guides/testing-timeouts.md)** with Node and this checkout. The first run checks the
backoff. The next two change which handler gets to act first. All three succeed. Only two retry.

## The Race Your Test Never Ran

*What your fake timers decide for you*

[Read the illustrated essay (PDF)](faithful-virtual-time/the-race-your-test-never-ran.pdf) ·
[Try the interactive edition (HTML)](faithful-virtual-time/the-race-your-test-never-ran.html) ·
[Run the JavaScript examples](../guides/examples/README.md)

Follow the result from the network to the line of code that uses it. Then try a different race.
An editor says “Saved” while you're still typing. Which version did it save, and when would your test have to look to catch the mistake?

## What a Virtual Clock Must Preserve

*The foundations of faithful virtual time* · Angel J Santiago · Edition 80 RC2 · 16 December 2026 · Awaiting peer review

[Read the paper (24-page PDF)](faithful-virtual-time/what-a-virtual-clock-must-preserve.pdf) ·
[Explore the article and proofs (HTML)](faithful-virtual-time/proofs.html) ·
[Try four presses (HTML)](faithful-virtual-time/four-presses.html) ·
[Reading guide and citation](faithful-virtual-time/README.md)

The paper asks which clock histories have identical futures, when a client still has time to intervene,
and how much a simulator must know about the future to reproduce a decision as events unfold.

Try the four-press exercise. If you know in advance which two modes the reference can finish in, you can match either
one without looking ahead. Now try to keep all three modes available with a single strategy. You need two extra reports
to see one future choice. Omitting the fixed start reports cuts the cost to one report. Converting either count to milliseconds would require a timing model.

The experiment uses isolated handlers, a designed listener and controlled opportunities to run callbacks.
Whether a deployed application both needs and allows this full three-way choice remains open.

**To use the HTML editions**, download the files and open them in a browser. GitHub displays their source.
Each page works offline on its own. Keep the [reading files](faithful-virtual-time/) together for links between them.
For the [Node examples](../guides/examples/README.md), use a checkout of the repository. The commands marked
**Private archive only** document the original study and require files outside the checkout.

## What did the challenge show?

Eight AI sessions sharing a workspace produced 24 test clients, each with two drivers. Six clients repeated
earlier decision logic, leaving 18 distinct families against a target of 22.

Of the 18 qualifying clients, 14 passed when timers ran punctually. Six of those 14 could fail on a schedule
the client was meant to handle. In all six comparisons, clock readings, service opportunities and allowed delays
changed together. The results cannot isolate the cause or tell us how often this happens in deployed applications.

The proposed checker, enumeration and dynamic programming each answered all 120 questions correctly.
The challenge established no practical advantage. A later analysis showed that none of the 48 drivers
could have exposed the gap between pairwise and joint replay.

## Which version should I use?

- For **package guarantees**, use the [temporal contract](../temporal-contract.md). The [request coordinator](../technical-report/experiments/experiment-c/README.md) is an example client.
- For the **paper's case study**, the clock and coordinator were pinned to [`47c1921`](https://github.com/apackdev/apack-clock/tree/47c192152f040a6dedfd7d94dd865e4c47903510). [PR #36](https://github.com/apackdev/apack-clock/pull/36) later fixed a case where the coordinator reported a caller abort as clock closure. The runnable guide uses the maintained code.
- For **implementation and conformance studies**, use [the technical report of 9 December 2026](../technical-report/README.md), subtitled *Contracts and Conformance for JavaScript Time Services*. It shares the paper’s main title. Its [release](https://github.com/apackdev/apack-clock/releases/tag/report-v3.5) contains its original evidence.

This selection includes reading copies and teaching examples. The full research archive remains private.
[Sources, adaptations and disclosures](faithful-virtual-time/NOTICES.md)
