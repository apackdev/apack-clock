# Replay the method comparison

The checker, explicit enumeration and forward dynamic programming each answer all 120 questions correctly. The proof reader accepts all 120 checker certificates.

Run from this directory with **Python 3.10 or later** and keep the [challenge inputs](../challenge/README.md) beside this directory. Only the standard library is needed.

```sh
python3 -B replay.py
```

[Expected output](expected.txt) includes the four simpler methods from the same comparison. For a byte comparison on systems with `diff`, run `python3 -B replay.py | diff -u expected.txt -`. A digest mismatch, rejected certificate or incorrect answer by any exact method causes an error.

## What runs

[The replay](replay.py) reconstructs the original 120 questions from 24 clients. It passes the same canonical JSON input to each solver. The archived answer key enters only in scoring. A false assurance is a yes when the correct answer is no. A false refutation is the reverse. Unresolved means the method withheld an answer.

| Method | How it decides |
| --- | --- |
| [Candidate](src/39/produce.py) | Finds feasible client paths for safety and coverage. For immediate replay it solves a game on reduced states. |
| [Explicit enumeration](src/40/rivals/rivals.py) | Tries every service mask. For immediate replay it compares the trees of legal delivery counts. |
| [Forward dynamic programming](src/40/rivals/rivals.py) | Merges equivalent states as the calendar advances, removes dead ends and compares viable continuations. |
| Punctual | Attempts every opportunity and extrapolates from those runs. This can err in either direction. |
| Singleton and pair | Bound the available verdicts using individual inspection answers or pairs of answers. |
| Lateness | Combines per-job timing bounds with two concrete service patterns. |

The final four methods abstain on all 48 immediate-replay questions. The six comparators in [rivals.py](src/40/rivals/rivals.py) share a transition model. Only the candidate supplies certificates. The [proof reader](src/39/readproof.py) checks path witnesses and blocked paths, or a winning strategy for the appropriate side, by reconstructing legal choices separately.

## Provenance and checks

The twelve Python modules under `src/` are unchanged copies of the V1 calendar solvers, their dependencies and the proof reader from *What a Virtual Clock Must Preserve*. The numbered directories preserve their imports. The unrelated split-input mode is outside this replay.

The driver checks three SHA-256 digests using compact, key-sorted JSON with a final newline. Each list is ordered by anonymous query ID.

* The input commitment covers all 120 identifiers and executable questions.
* The proof commitment covers each identifier, definitive status flag, reader decision, certificate size and SHA-256 of the encoded candidate answer. Individual answers have no trailing newline.
* The answer digest was computed for this release from the original forecast records. It covers all 840 answer objects, including candidate evidence, grouped by query ID and method. It omits process measurements.

This is an offline reconstruction of answers in one process. It does not repeat the original prediction sequence, resource caps, performance measurements or selection of qualifying families. The [separate challenge replay](../challenge/README.md) recomputes the answer key from legal histories and repeats the retrospective preview comparisons. The original questions share inputs. A tie on these examples leaves relative performance on other workloads open.
