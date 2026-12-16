# A discarded zero changes which future can be matched

[Six-callback tree](public45.md) · [Public observations](../reproduction/theory/45A/zero.mjs) · [Checks](../reproduction/theory/45A/zero.py) · [Receipt](../reproduction/theory/45A/zero.txt)

**Hold the two source trajectories and all five service opportunities fixed.** A real wall look and a hypothetical cached answer both give zero. Both clocks support exactly the same 32 complete delivery-count words. Even counting the entire sequences of remaining verdict sets gives the same answer on each. The cached version nevertheless needs one epoch of advance information to match the real version's decisions.

## One service opportunity selects a branch

Read zero at active and wall zero. Register W with `until(1)`, R with `after(1)`, then four further callbacks with `after(3)` through `after(6)`. Each callback records only its identity. With service withheld, move to active 1 and wall zero. Discard a real `now()` result on H or the stored zero on V. The injected readers confirm that only H samples the wall at active 1.

At service epoch t from 1 through 5, move to active t + 1 and wall 3. Take a mandatory wall look, then either offer one opportunity or skip. After epoch 1 service, retire both W and R. After each subsequent opportunity retire the job due at that cut, including after a skip.

At epoch 1 the wall target projects to active 0. On H the last look moves the lower bound to 1, so W ties R's deadline with a newer ticket and R wins. On V the bound is 0, so W wins. Hence attempting the first opportunity delivers R on H and W on V. Skipping delivers neither. Every later opportunity can deliver just the callback due there. Every attempt mask gives its own count word on both sides.

Use the [same terminal decision tables](public45.md). The receipt of R selects F, otherwise take G. Epochs 2 and 3 choose the column, 4 the pair and 5 the letter. In the second client receipt of W reverses the final choice. Thus R and W perform the roles of the original first two bits with **one** shared opportunity.

## What the missing look costs

Through cut 3, including the empty prefix, all three verdicts remain possible on every history. At cut 4 only a pair remains. The same complete multiset occurs on both clocks for both clients.

| Pair at cut 4 | Final words ending in first letter | Final words ending in second letter |
|---|---:|---:|
| AB | 6 | 6 |
| AC | 6 | 6 |
| BC | 4 | 4 |

These are counts over legal histories. The table omits the link from each prefix to its available continuations. Holding the **same** count word fixed reveals the distinction directly. With the first client, 10110 ends in A on H and B on V, while 11010 ends in B on H and A on V. The other 30 verdicts agree. With reversal on W, all 16 words beginning in one change verdict.

* **H to V, zero preview fails.** Let H use the first two opportunities. H has F's Y and Z entries available. V must already have chosen a half of G, which loses either Y or Z. Choose the missing entry on H at cut 3. At 4 choose a pair unavailable from V's entry. At 5 demand the letter unavailable in V's chosen pair. Reversing the final choice cannot restore a missing letter. For any proposed strategy the argument supplies one fixed input word.
* **H to V, one epoch suffices.** Skip V's first opportunity. At 2 the reference counts through 3 identify its entry. Choose column 00 for X, 01 for Y or 11 for Z on G and copy the final two counts. This settles the minimum.
* **V to H, zero preview suffices.** Skip the first opportunity on H to select G. Copy the remaining counts, reversing the last one if the second client saw W on V.

## What was tested

Run `python3 -B reproduction/theory/45A/zero.py` from the archive root. The [pinned injected controllers](../reproduction/clock/provider.mjs) run 32 masks in each preparation, 128 executions across the two profiles. Two terminal clients read each log. The [raw calendar interpreter](../reproduction/theory/40/truth/raw_oracle.py) checks deliveries, waiting counts, terminal verdicts and the zero-preview game. The constructive replies are checked on every complete word and for consistency on each disclosed prefix.

The interpreter requires a look in each calendar epoch. Its first epoch has no service and reads (1,0) on H or (0,0) on V. The actual controllers both pass through active 1. The bypass makes no look there. Inserting a redundant look at zero and then jumping to active 2 preserves W's boundary and R's deadline. The later four deadlines are unchanged. Removing the common forced count zero from the calendar leaves exactly the five service cuts above, with no extra disclosure at that preparatory cut at zero preview.

This is a constructed three-verdict client with unconditional first-cut retirement. The retry safety problem has different cancellations and a different requirement. The bypass illustrates a hypothetical substitution. Neither pinned implementation is alleged to cache this answer. These are exposed checks with no new application scores or measurements of native scheduling.
