# How much information does a test need?

One extra tick in a wall target can cost an extra copy of a clock. One extra round of disclosure can make a replay possible. [The program](replay.py) checks both claims on the finite examples in *What a Virtual Clock Must Preserve*.

From this directory, use Python 3.9 or later with the standard library.

```sh
python3 -B replay.py
```

The program takes no input and writes only to the console. A discrepancy raises an error. The complete output should match [expected.txt](expected.txt). You can also check it with `python3 -B replay.py | diff -u expected.txt -` on systems with `diff`.

## How many copies?

Look at the last two rows in the first table. Change the second wall target from 3 to 4, holding active time at 19. In both cases there are 286 behaviors. Verifying a proposed behavior takes up to seven copies. A test suite fixed in advance needs 27. If you can choose each test after seeing the previous answers, the optimum rises from **eight to nine**.

The inputs and expected costs come from the opening table of Supplement D, “How many copies reveal an unknown clock history?” in research edition 49. This implementation reconstructs the table in three steps.

1. Try each registration order and each possible duration deadline, for 4,944 preparations across the four rows. At each offset, sort the due jobs by projected deadline and ticket. Count how many wall jobs precede the duration. Compare every answer with the formula in D1. The tested range runs from the first target through the last target plus active time minus one. Below it every rank is zero. Above it all walls beat the duration.
2. Collapse identical rows of answers. If two rows differ in just one column, that test is compulsory for either proposal. Check that each row’s compulsory tests already isolate it. The largest such set gives the verification cost. Their union gives the size of a minimum fixed suite.
3. For each remaining candidate set, try every test that splits it. Charge one copy plus the largest cost among its possible answers. Keep the cheapest choice. This search uses the full response table. Separately evaluate D3’s recurrence and check it against the search. The capacities start at two and must reach 20 for the last two rows. One layout reaches 20 when the other reaches only 18.

The minimization assumes D1’s reduction of arbitrary serial experiments on identical preparations to one rank per copy. The check compares ranks with literal queue order for the indicated tests. The proof in D1 covers other continuations. A public controller can make an additional wall observation while cancelling a job, outside this model.

## How much preview?

The retry comes from §§1–2 and 7. Keep the actual wall look and one slot in each epoch on the reference side. Each tested driver either makes that look or returns a stored reading, and has the two slots split or both early. Try every attempt mask, cancel after the first epoch if expiry ran, and record **delivery counts**. Several masks can give the same word. `None` means that even seeing the complete input cannot recover a missing verdict.

The three-letter case uses the different client in §§8–9 and the note “Which choices must remain possible together?” All six jobs are registered at zero. Both first jobs retire after the first epoch. Each remaining job has just one chance to run, at its own due epoch. All five-bit words are legal. For each prefix, collect the letters its completions can still produce. Count sequences of those sets, once per complete word. The six counts agree across the two games.

The solver tries every needed disclosure before allowing a reply. Every legal disclosure must be answerable. At a reply it suffices to find one legal choice that wins against all later disclosures. Only the final verdict must agree. The solver tries preview lengths in increasing order. It uses neither a split-depth formula nor a prescribed winning policy.

**One round is necessary from the real read to the stored answer. The reverse needs none.** The program also checks both directions of the four-bit comparison, the swap in §8, the field guide’s alternative choice of column, the reverse policy and every binary grouping of the three letters. Each grouping may use its own strategy.

These are deterministic calculations on specified inputs. They provide no timing measurements, host scheduling frequencies, general complexity proof, or evidence of independent replication. No JavaScript package, browser, network access or research archive is required.
