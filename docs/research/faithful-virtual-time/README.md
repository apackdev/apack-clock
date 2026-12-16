# What a Virtual Clock Must Preserve

*The foundations of faithful virtual time*  
Angel J Santiago · Independent Researcher · [ORCID](https://orcid.org/0009-0002-9831-4800)  
Research edition 49 RC1 · 16 December 2026 · Awaiting peer review

Your client sets a 100 ms timeout. A reply arrives after 110 ms. Can the client still accept it on the first attempt?

## For JavaScript developers

Start with [**What Your Fake Timers Aren’t Testing**](developer/output/pdf/what-your-fake-timers-arent-testing.pdf). Predict the result, then [try both schedules](developer/README.md). The [actual request coordinator](paper/request.md) shows how the same choice arises in a client using `@apackdev/clock`.

## For researchers

Read the [article](paper/article.md) or [20-page PDF](paper/report.pdf). The [proof guide](paper/README.md) connects serial histories, service calendars and decisions made with limited information. The [source comparison](paper/literature.md) explains how the cost of one observation changes a classical search problem.

## To check the results

The [reproduction guide](reproduction/README.md) covers the pinned clock, finite checks and seven methods on the same 120 decisions. All three exact methods got all 120 right. The challenge fell below its target for distinct families. It did not demonstrate a practical advantage for the proposed checker.

Extract the full folder and open [the offline reader](index.html) for both editions and the interactive examples. Run `python3 -B verify.py` at the top of the folder with Node 24.16.0 and Python 3.14.4. No network or package installation is required for this check.

[Candidate notes](RELEASE-NOTES.md) · [Citation](CITATION.cff) · [File digests](SHA256SUMS) · [Earlier report v3.5](https://github.com/spankyed/apack-clock/releases/tag/report-v3.5)
