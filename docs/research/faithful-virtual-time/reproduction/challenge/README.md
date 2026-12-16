# Replay the 24-client challenge

Run from this directory with Python 3.9 or later. The replay uses only the standard library, reads the two JSON files beside the script and writes its report to standard output. No package installation or network connection is needed.

```sh
python3 -B replay.py
```

Compare the full report with [expected.txt](expected.txt). The script exits with an error on a mismatched archival digest, client answer or control. For an exact text comparison on systems with `diff`, run `python3 -B replay.py | diff -u expected.txt -`.

## What the numbers mean

Of 24 submitted clients, 20 passed the punctual test. Nine of those 20 could fail on the reference schedule. Restricting the pool to 18 qualifying families leaves **six misses among 14 punctual passes**. A1, B5, B6, C5 and C6 have both acceptable and forbidden reference results. Every legal D5 reference run fails.

The five letters per client give yes (Y) or no (N) in this order.

1. Does every legal reference run satisfy the requirement?
2. Can the punctual driver produce every named reference result?
3. Can one punctual policy match those results without preview?
4. Does the alternative driver cover every named reference result?
5. Can one alternative policy match those results without preview?

The preview columns give the minimum number of future epochs needed to choose each reply. `None` means a result is missing, so even full preview cannot help. The pass bit records membership in the client's acceptable set.

| Observation on all 24 alternatives | Missing | Positive preview | Immediate |
| --- | ---: | ---: | ---: |
| Named result | 4 | 4 | 16 |
| Pass or fail | 3 | 0 | 21 |

A2, B2, C2 and D2 need 1, 2, 3 and 1 epochs respectively for their names. C3 alone gains coverage when names become pass bits. **Two of 14** qualifying alternatives with named coverage need preview. This denominator counts covered alternatives. The six misses above use punctual passes.

## From calendars to decisions

[clients.json](clients.json) gives the executable inputs. Jobs in registration order have a kind, target and inclusive cutoff. Each side has a tape of active and wall readings, a list of service epochs (ties allowed), a rule and a delay. Epochs start at one, job indices at zero. Each mask bit selects one opportunity, earliest in the low bit.

* At each poll, `after` jobs use active time. An `until` job crosses at the running wall maximum. Subtract its wall overshoot from current active time. A projection at or before the previous active reading takes that reading and a fresh ticket. Other jobs retain registration order for ties.
* A selected slot serves the first due live job by time and ticket, if any. After service, `inspect` tests prior delivery and follows the no or yes branch in that order. A `withdraw` cancels a live job. Cutoffs apply last. Service continues after `stop` fixes a verdict.
* At first eligibility, start an inclusive window through that epoch plus the delay. If the job's effective cutoff comes earlier, the obligation lapses. Rule P requires service of that job in the window, F requires any delivery, and `optional` imposes no requirement.

The replay tests 836 masks once across 72 calendars. Of 483 legal masks, 217 are reference, 37 punctual and 229 alternative. It checks that each sequence of delivery counts determines one verdict on its side. Working backwards from matching verdicts, a pair of prefixes survives if every next reference disclosure admits a surviving virtual reply. At epoch *t* with preview *k*, disclosure reaches through *t + k* or the end of the tape.

As retrospective controls the script checks every binary comparison against the difference in last split depths, floored at zero for covered nonconstant references. It also accepts one reference result at a time in the four positive-preview cases. In D5, removing the second withdrawal preserves legality, deliveries and result on all 28 original masks. Changing the third reference wall reading from 2 to 1 and selecting every slot yields `FILLER` with the withdrawal and `OVERLAP` without it.

## Provenance and limits

The V1 challenge for *What a Virtual Clock Must Preserve* commissioned eight AI author sessions from the same model family in a shared workspace. A through D cover storage, coordination, interfaces and batch workflows. Positions 1–4 in each area had assigned outcomes and positions 5–6 were open. These are selected examples. The counts estimate no population rate.

The executable fields come from the original 24 submissions. The main virtual side is called `punctual` here. [archive.json](archive.json) pairs the five anonymous query identifiers per client with the archived judgments and qualification flag. Six submissions repeated earlier logic or another submission. The flags retain those judgments. The forecast record covered the mechanical shape screen and omitted the separate relatedness decisions.

[replay.py](replay.py) adapts the study's calendar interpreter and retrospective preview analysis. It checks three SHA-256 digests copied from the V1 commitments.

| Reconstructed record | How to check it |
| --- | --- |
| Blinded input | Expand each client into five questions, restore the original field names and sort by query ID. |
| Qualification | Serialize the 24 flags in A1–D6 order. |
| Reference judgments | Recompute every decision, legal mask count, first mask for each result and digest of the legal histories. Sort by query ID and include the original input and forecast digests. |

Records use compact JSON with sorted keys and a final newline. Each history digest covers one such record per legal mask in ascending order, including deliveries, counts, inspection answers, waiting counts, verdict and mask. The forecast digest is copied metadata. These checks demonstrate agreement with the recorded data. They cannot independently date the original work.

The replay takes the submitted requirements and qualification flags as given. It does not rerun the authorship or similarity assessments, competing methods, certificate checks, package executions, edit rehearsal or performance measurements. Minimum positive preview, pass-bit comparisons and the controls were analyzed after scoring. The 120 answers share clients and calendars.
