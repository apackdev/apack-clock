# Six callbacks and a choice that cannot be postponed

[Public executions](../reproduction/theory/45A/public45.mjs) · [Checks](../reproduction/theory/45A/public45.py) · [Receipt](../reproduction/theory/45A/public45.txt)

**Two calendars give the same complete sequences of remaining verdict sets, with the same multiplicities. One cannot reproduce the other at zero preview.** The following finite example uses one common client and moves one service opportunity from epoch 1 to epoch 2.

## A decision by six receipt bits

Start active and wall time at zero and register one callback with `after(i)` for each i from 1 through 6. Move both readings to i and look at the wall before service in epoch i. Retire callback i immediately after service there. In each listed epoch, offer one opportunity to serve the head or skip. Only callback i can run in epoch i. The resulting six delivery counts are also the six receipt bits. Both sides have 32 legal masks and each mask gives a distinct count word.

| Side | Opportunity epochs | Forced zero |
|---|---|---|
| H | 1, 3, 4, 5, 6 | Bit 2 |
| V | 2, 3, 4, 5, 6 | Bit 1 |

The callbacks record their identities. At the end, bit 1 selects row F if one and G if zero. Bits 3 and 4 jointly select a column. In the first client bit 2 has no effect.

| Row | 00 | 01 | 10 | 11 |
|---|---|---|---|---|
| F | X | X | Y | Z |
| G | X | Y | X | Z |

The selected entry then offers two pairs. Bit 5 picks the left or right pair and bit 6 picks the first or second letter, with zero first in both choices. The final letter is the only verdict.

| Entry | Bit 5 zero | Bit 5 one |
|---|---|---|
| X | AB | AC |
| Y | AB | BC |
| Z | AC | BC |

## What matching all the observations misses

For each complete word, after every prefix including the empty one, record the set of verdicts still attainable by extending that prefix. All three letters remain possible through epoch 4. Each row contains X twice, Y once and Z once. The resulting pair counts over the four columns and the two values of bit 5 are three AB, three AC and two BC. On either side there are two initial choices. Each pair can end either way. The table gives the full multiset for **each** calendar.

| From the empty prefix through epoch 4 | After 5 | After 6 | Complete words |
|---|---|---|---:|
| ABC at each cut | AB | A | 6 |
| ABC at each cut | AB | B | 6 |
| ABC at each cut | AC | A | 6 |
| ABC at each cut | AC | C | 6 |
| ABC at each cut | BC | B | 4 |
| ABC at each cut | BC | C | 4 |

These are counts over complete words. They give no scheduling probabilities. The observations forget which continuations belong to the same earlier prefix. In particular, they discard the actual counts used as input to the simulator.

## Why one epoch is necessary and sufficient

The replay rule discloses reference counts through the current epoch plus the allowed preview before each irrevocable response.

* **H to V, zero preview.** Let H set bits 1 and 3 to one. Its next choice can still select either Y or Z. V uses row G. Its bit 3 leaves either X and Y, or X and Z. At bit 4 let H select the missing entry. Whichever entry V chooses, at bit 5 H can select a pair unavailable from that entry. At bit 6 H can demand the letter missing from V's chosen pair. For any proposed strategy this procedure defines a fixed defeating H word.
* **H to V, one epoch.** Skip V's bit 2. By epoch 3 the disclosed H counts identify its entry. V can choose column 00 for X, 01 for Y or 11 for Z, then copy bits 5 and 6. Thus the minimum preview is one.
* **V to H.** Skip H's bit 1 to force row G. Copy V's bits 3 through 6 as disclosed. The minimum preview is zero.

A second common client uses the exclusive OR of bits 2 and 6 to choose the final letter. This makes the moved opportunity consequential. Each V word with bit 2 set changes verdict, 16 of 32 per profile. The two letters are exchanged within a pair, preserving the entire multiset and the obstruction. The forward strategy still skips bit 2. In reverse, H copies bits 3 through 5 and uses the disclosed exclusive OR at 6.

## Executable boundary

Run `python3 -B reproduction/theory/45A/public45.py` from the archive root. The [provider](../reproduction/clock/provider.mjs) drives both pinned deadline and exact controllers at the specified cuts. All 128 executions use ordinary public interfaces with injected sources. Both terminal clients read each log, supplying two interpretations of the same execution. The script checks actual callback identities by epoch and waiting counts against the [slot interpreter](../reproduction/theory/40/truth/raw_oracle.py), independently computes verdicts from explicit inspection trees and compares the complete multisets. It compares the raw zero-preview game with the [residual tree solver](../reproduction/theory/44B/bitgame.py), checks one-epoch success and directly tests every word against the two constructive strategies.

This is an exposed mathematical control under optional service. No native timing, incidence or application performance estimate follows. The frozen scores are unchanged.
