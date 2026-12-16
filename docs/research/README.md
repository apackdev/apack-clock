# What makes virtual time faithful?

A request can succeed in both your test and your application, yet the test sends two requests and the application sends one.
Checking only `outcome.kind === 'succeeded'` would miss the extra request.

[**Run the timeout example**](../guides/testing-timeouts.md) with the current `@apackdev/clock` code, or
[read the JavaScript edition](faithful-virtual-time/developer/output/pdf/what-your-fake-timers-arent-testing.pdf).

## What a Virtual Clock Must Preserve

*The Foundations of Faithful Virtual Time* · Angel J Santiago · Research edition 49 RC1 · 16 December 2026 · Awaiting peer review

Start by naming the decision your test has to get right. Will the client retry? Can it accept an expired result?
The paper studies which past observations a clock can forget, which callbacks the host can deliver before the next decision,
and whether a simulator can make the same choice using only information available at that moment.

| Question | Where to start |
| --- | --- |
| Can a result beat an overdue timer? | [The 110 ms request](faithful-virtual-time/paper/request.md) and [recorded runs](faithful-virtual-time/reproduction/clock/request.txt) |
| Can reading a clock and discarding the answer change what runs next? | [Article](faithful-virtual-time/paper/article.md) · [20-page PDF](faithful-virtual-time/paper/report.pdf) |
| When can two histories share a state? | [Proof guide](faithful-virtual-time/paper/README.md) · [Prior work](faithful-virtual-time/paper/literature.md) |
| Did simpler methods do as well? | [Study design and limits](faithful-virtual-time/paper/evidence.md) · [Method comparison](faithful-virtual-time/reproduction/methods/README.md) |

The challenge used 24 clients written across eight AI sessions. Eighteen distinct families qualified against a target of 22.
Of 14 qualifying clients that passed with punctual service, six had an unsafe outcome under the reference rules.
Those counts describe this challenge alone. The proposed checker, enumeration and dynamic programming each answered all 120 questions correctly.
The study established no practical advantage for the proposed checker.

## Run the study

From the repository root, using Node 24.16.0 and Python 3.14.4, run

```sh
cd docs/research/faithful-virtual-time
node reproduction/clock/request.mjs
python3 -B verify.py
```

The first command after changing directories runs the scripted request comparison. The second checks the files and replays the computations.
Open [index.html](faithful-virtual-time/index.html) from disk for the interactive editions. Keep the folder intact.
To change an example, work on a separate copy.

[Reproduction guide](faithful-virtual-time/reproduction/README.md) · [Candidate notes and rights](faithful-virtual-time/RELEASE-NOTES.md) · [Citation](faithful-virtual-time/CITATION.cff)

## Which version am I reading?

* **Current package.** The [temporal contract](../temporal-contract.md) defines the clock’s guarantees.
  The [request coordinator](../technical-report/experiments/experiment-c/README.md) is an example client.
* **Research edition 49 RC1.** The [study snapshot](faithful-virtual-time/README.md) uses [`47c1921`](https://github.com/spankyed/apack-clock/tree/47c192152f040a6dedfd7d94dd865e4c47903510).
  It reproduces an earlier case where the example reported a caller abort as clock closure.
  [PR #36](https://github.com/spankyed/apack-clock/pull/36) fixed that distinction in the maintained example.
* **Technical report v3.5.** The earlier work shares the main title. Its subtitle is [*Contracts and Conformance for JavaScript Time Services*](../technical-report/README.md).
  Use it for the original implementation studies, evidence and experiment runners.
