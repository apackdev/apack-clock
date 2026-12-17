# What a Virtual Clock Must Preserve

*The foundations of faithful virtual time* · Angel J Santiago · Independent Researcher · [ORCID 0009-0002-9831-4800](https://orcid.org/0009-0002-9831-4800)

Edition 80 RC2 · 16 December 2026 · Awaiting peer review

| Start here | In this folder | In the repository |
| --- | --- | --- |
| Why can a 110 ms result beat a 100 ms timeout? | *The Race Your Test Never Ran* · [PDF](the-race-your-test-never-ran.pdf) · [Interactive essay](the-race-your-test-never-ran.html) | [Run the request](../../guides/testing-timeouts.md) |
| When does testing every pair fall short? | [Four presses](four-presses.html) · [Paper, §§6–8](what-a-virtual-clock-must-preserve.pdf) | [Scope of the experiment](../README.md) |
| What must a simulator remember or foresee? | [Article and proofs](proofs.html#article) · [Paper PDF](what-a-virtual-clock-must-preserve.pdf) | [Live examples](../../guides/examples/README.md) |

Download the HTML files to use them. Each opens directly in a browser with no server or external assets.
Keep the folder together for links between the readings. Links in the repository column assume a full checkout.
The PDFs are the original reading copies. The HTML editions add navigation and exercises for this selection.

## Finding the proofs

Use the contents in [the HTML supplement](proofs.html). It contains the article, proof guide and supporting sections.
The links below also work when this folder is open on disk in a Markdown reader.

- [Histories](proofs.html#histories) and [service opportunities](proofs.html#calendar) explain what can change when a clock reading or a dispatch opportunity disappears.
- [Request coordinator](proofs.html#request) traces the difference between resolving a Promise and acting on its value.
- [Replay game](proofs.html#tests), [preview costs](proofs.html#costs) and [four-press experiment](proofs.html#handlers) develop the pairwise and joint results.
- [Challenge](proofs.html#evidence), [related work](proofs.html#literature) and [source notes](proofs.html#precedents) give the evidence and limits. The last section corresponds to `precedents.md` in the manuscript.

Dotted underlines mark references to omitted files. Each shell block marked **Private archive only** needs the
original study files. For runnable examples, see the [JavaScript guide on GitHub](https://github.com/spankyed/apack-clock/blob/master/docs/guides/examples/README.md).
The guide [maps the essay’s `timeout.mjs` to the maintained client](https://github.com/spankyed/apack-clock/blob/master/docs/guides/examples/README.md#following-the-essay).
The [log-order example](../../guides/examples/log-order.mjs) illustrates the ordering rule with invented events.

## Citation and verification

Angel J Santiago (2026). *What a Virtual Clock Must Preserve. The foundations of faithful virtual time.*
Edition 80 RC2. Research manuscript awaiting peer review. [Citation metadata](CITATION.cff) · [Notices](NOTICES.md)

From the repository root, run `python3 -B scripts/check-research.py` to check the [file hashes](SHA256SUMS),
links and contents of this selection. The check does not reproduce the underlying research studies.
