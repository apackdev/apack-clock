# Reproduce the results

Extract the complete archive. Open a terminal in the directory containing `index.html` and `verify.py`. Use Python 3.14.4 and Node 24.16.0 for the tested configuration. Leave Python assertions enabled. Node must support TypeScript stripping. The standard check uses no network, installation, browser or system timers to decide which schedule wins.

~~~sh
python3 -B verify.py --integrity-only
python3 -B verify.py
~~~

The first command checks the file list, hashes and relative links. The second also runs the computations below and compares their results with the included records. It prints `OK` on success and exits with an error on a mismatch. Keep generated files outside this folder. A hash detects changes relative to a trusted copy of the manifest. Use the separate archive checksum to check the download before extraction.

## Start with the 110 ms reply

~~~sh
node reproduction/clock/request.mjs
node reproduction/clock/precision.mjs
~~~

In the first program, answer the same question for three schedules. Does the client start a second attempt? Punctual service gives a retry. Delaying the wake lets the first reply win if the client acts on it first. Delivering the overdue timeout first can still lead to a retry. See the [ordering and reaction details](../paper/request.md). The second program tests what the public readings reveal about a strict deadline.

## What the checker repeats

| Computation | What to compare |
| --- | --- |
| [Pinned clock](clock/) | [Request traces](clock/request.txt), [precision controls](clock/precision.txt), [duration](clock/duration.txt), [partitions](clock/partition.txt), [authorization](clock/authorization.txt), [split driver](clock/split.txt) and [arithmetic frontier](clock/example.txt) |
| [Developer examples](../developer/README.md) | The attempt and autosave tests, timeout schedules, three-slot runs, retry logs and the printed examples in the article and field guide |
| [Independent finite calculations](math/README.md) | Four minimax layouts, the asymmetric replay game and the effect of grouping outcomes |
| [Theorem checks](theory/45A/) | Type counts, short witnesses, two JavaScript realizations and bounded instances of a quantified reduction. Also [service boundaries](theory/49/boundaries.txt), [retry decisions](theory/45/retry.txt) and a [separating probe](theory/17B/example.json) |
| [24 applications](challenge/README.md) | Reconstruct the 483 legal histories from 836 masks. Recompute the 120 answers and retain the original eligibility decisions |
| [Seven methods](methods/README.md) | Compare 840 answer objects, validate 120 certificates and check their aggregate digest |

The folders under `theory` preserve the import layout of the checked programs. A finite computation can expose a false assertion. The [proofs](../paper/README.md) give the general arguments. The [study record](../paper/evidence.md) distinguishes prospective predictions from examples chosen after observing results.

## Which clock runs?

[package.json](package.json) maps the six public entry points of `@apackdev/clock` to the [included TypeScript](vendor/src/). This private module map exercises the pinned implementation without a registry. The [experiment C client](vendor/docs/technical-report/experiments/experiment-c/consumer.ts) and [contract](vendor/docs/temporal-contract.md) come from the same commit. The shipped clock files retain their original licenses. A separate comparison with a locally compiled and packed checkout reproduced the clock traces. For that additional workflow see the [developer build instructions](../developer/README.md).

## Limits and optional builds

The challenge replay reconstructs answers from the submitted programs. It accepts the archived relatedness assessments as inputs. It does not rerun commissioning, assess independence, recreate a forecast date, repeat the process race, reproduce historical resource measurements or estimate production frequencies. The historical studies are summarized in the supplement. This archive carries the selected computations listed above.

To rebuild the research HTML, run `python3 -B paper/build.py` and redirect stdout outside this folder. Use Pandoc 3.14. The unchanged file should match [reading.html](../paper/reading.html). To compare the PDF, run `python3 -B paper/pages.py` with pypdf, ReportLab, Poppler, Pandoc, Tectonic with its cached bundle and the STIXGeneral, STIX Two Math and Menlo fonts. This compares page text, external destinations and all 20 rendered pages at 96 dpi on the build system. PDF metadata and font rendering can vary across systems. The [developer build](../developer/README.md) has its own layout checks and optional live browser examples.
