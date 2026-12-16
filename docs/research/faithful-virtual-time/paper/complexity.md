# Can matching remain hard after the observations agree?

[Translator](../reproduction/theory/45A/hard45.py) · [Checks](../reproduction/theory/45A/checkhard.py) · [Receipt](../reproduction/theory/45A/hard.txt)

## Theorem 45A.4 · The same six records

For every fixed integer preview $\delta\ge0$, deciding whether V can match H's terminal verdict online is PSPACE-complete even with **identical multisets of complete histories of remaining verdict sets**. The promised equality can also be checked as part of membership in the restricted language.

Use the known-calendar game. Before each virtual count at epoch t, disclose the reference counts through $\min(t+\delta,T)$. Require a single strategy, with the full disclosed history, for every legal reference play. The integer tape, jobs, opportunities and common finite inspection tree are explicit and may grow. All inspections occur at the end. There are no client withdrawals, hidden actions or later registrations. Each path inspects at most $\lceil\log_2 J\rceil+7$ distinct labels for J jobs, with no repetition on the path.

The restriction holds separately for each of the following classes.

1. **Move one opportunity.** Unit readings, optional service, one `after` job per job epoch eligible only there, at most one opportunity per epoch, equal total opportunity counts. Move just the opportunity at 1 to 2. No jobs compete.
2. **Change one wall look.** Keep every service opportunity, every registration and every service reading fixed. Before service, take a wall look returning zero or bypass it with the stored zero. Exactly two initial jobs compete once. The legal count-word domains are identical, even with each word identified by its actual counts. Their associated verdicts may differ. The formal tape encoding below includes a slotless preparatory epoch.

Both sides attain A, B and C. In either construction every history of the sets $C(p)$ from [45A.3](classes.md) is ABC up to a single common cut, then one pair, then a letter in that pair. There are just six such sequences with positive multiplicity. Every grouping into two verdicts has a zero-preview match in **both** directions. The final letter within each pair is freely selected at the last epoch. For each nonconstant grouping some available pair crosses the grouping, so the last split for both sides is the last epoch.

### Upper bound

Keep one pair of partial histories and traverse the disclosure game in depth-first order. Process each reference count at its disclosure time, before any tied virtual count, with initial disclosures in chronological order. Require all viable reference children and some viable virtual child. Prune a prefix with no legal completion by a separate depth-first search. Counts determine each action and answer on each side. At the horizon evaluate the common tree and compare letters. Storing entire histories and counters at every recursive level uses polynomial space in this explicit input. The general membership argument also permits adaptive clients and service obligations.

To check the promised equality, enumerate candidate sequences of nonempty subsets of the three letters through the horizon. For each candidate, on each side enumerate binary count words once and count legal matches. Compute the set at any prefix by enumerating its completions, retaining three flags. No histogram needs to be stored. At most $T+1$ bits per counter suffice. One can likewise check the exact six positive sequences and other stated restrictions in polynomial space. An algorithm may be exponential in time here.

## Lower bound

Start with true quantified 3-CNF in prenex form, a [PSPACE-complete problem, Theorem 12.5](https://www.cs.toronto.edu/~vassos/teaching/c63/handouts/3CNF-TQBF.pdf#page=1). Assume at least one variable and one nonempty clause, with each clause containing one to three literals. Map empty conjunctions to $\exists x\,(x)$ and formulas with an empty clause to $\forall x\,(x)$. Denote the numbers of variables, universal variables and clauses by n, u and c. Define

$$
k=\lceil\log_2(u+c+1)\rceil,\qquad m=2u+c+1 .
$$

We use the assignment and later challenge from 44B. The earlier constant outcome on a failed test would reveal when a verdict became inevitable. Here every test result leads to a choice with the same remaining verdict sets and frequencies. Only the order of opportunities to make the choices distinguishes them.

### 1. A preliminary choice, an assignment and a challenge

Lay out J jobs at distinct epochs. Each job has a window containing only its own epoch. One optional slot gives one free bit, the delivery count. No slot forces zero.

* At epoch 1 only H has an opportunity. Call its bit the marker. At epoch 2 only V has an opportunity. Call this bit the switch. After that use identical opportunities on both sides.
* Provide n assignment bits in quantifier order and then k selector bits, most significant first. Both sides choose their own bits. Any leading or intervening gap epochs have no jobs or slots.
* Each side's local tree uses the selector to choose an index $i\in\{0,\ldots,m-1\}$, called the tag. A selector $j\in[1,u]$ chooses tag $2j-1$ or $2j$ according to that side's jth universal bit. Selector $u+j$ for clause j chooses tag $2u+j$ if the marker is one or the clause is satisfied locally, and tag 0 otherwise. Any remaining code, including zero, chooses tag 0 without testing a clause. On these no-test codes only, the switch reverses the last binary choice below.

The tag and the reversal flag are fixed before the next block. The actual inspection can wait until the end because only these earlier bits determine them.

### 2. How to force the same tag with only three letters

Supply the following bits in chronological order to **both** players, each free.

$$
a_0,a_1,\ldots,a_{m-1},\quad b_{m-1},b_{m-2},\ldots,b_0,\quad y,z .
$$

Separate every consecutive pair of job epochs after 2 by $\delta+1$ ticks, including the gap from 2 to the first assignment. The two special epochs stay adjacent. Thus no consequential response sees a later free reference bit. The initial reference bit at 2 is forced zero.

For tag i, take the sum $a_i+b_i$. Values 0, 1 and 2 choose X, Y and Z respectively in the following table. Bit y selects a column. Bit z, reversed if required, selects the letter within it.

| Choice | y = 0 | y = 1 |
|---|---|---|
| X | AB | AC |
| Y | AB | BC |
| Z | AC | BC |

Once two different rows have been fixed, H can choose a pair absent on V. After V chooses a pair, H can still demand a letter V lost. The reversal leaves both letters possible.

Suppose H fixed tag i and V fixed tag j.

* If $j<i$, V commits to $a_j$ before seeing $a_i$. A virtual zero rules out Z. H takes $a_i=b_i=1$. A virtual one rules out X. H takes both zero.
* If $j>i$, V has fixed **both** of its bits before H discloses $b_i$, by the opposite order of the second block. Given its already disclosed $a_i$, H still has two different possible sums. It chooses the one differing from V's sum, or either if both differ.
* With $i=j$, copy the designated bits and y. At z compensate for any difference of reversal flags. This is a legal online reply.

For an earlier H prefix compatible with a proposed deterministic strategy, a losing extension may be selected using that strategy's known replies. This produces one legal H word defeating it. No communication of V's private choices back to the physical reference is needed. The argument depends on the disclosure order even when the two players inspect the bits only at the end.

### 3. Equivalence to the formula

If the formula is true and H skips the marker, skip the switch and copy all remaining bits. If H takes the marker, V copies disclosed universal choices and chooses its existential bits by a winning formula strategy. It copies the selector. Every reachable universal challenge returns the same tag and each clause is satisfied. It can again skip the switch. Matching the tags permits a win.

Conversely fix H's marker to one and all its existential bits to zero. Its universal bits are arbitrary. Before any selector bit is seen the simulator has fixed an assignment. If any virtual universal differs, challenging that variable selects a tag that V cannot produce by **any** selector. If any clause is false on V, challenge it. The reference marker guarantees its tag and V's missing marker precludes it. Either contradicts the tag comparison. Hence every universal is copied and every clause is true. Reading V's existential choices in order gives a winning strategy for the formula, since those choices see no later universal bit. This proves the reduction.

### 4. Exact agreement of complete observations

At every prefix before y, all three letters remain attainable. Even after a row has been fixed it still admits all three. Fix the bits through the selector. Among the 16 assignments of the four relevant response bits $a_i,b_i,y,z$, the three rows have weights 1, 2 and 1 before choosing y and z. Consequently each letter within AB occurs three times through that pair, each within AC twice, and each within BC three times. Reversal merely permutes assignments. This argument works for every selector and every assignment, including failed clauses.

There are $J=2+n+k+2m+2$ jobs, one missing slot per side and $2^{J-1}$ complete words. Unselected response bits have no effect. Sum over the fixed earlier bits and unused response positions. For each endpoint within the three respective pairs the multiplicities on each side are

$$
(3,2,3)\,2^{J-5}.
$$

No judgment about formula truth is used. A verifier knowing the six sequences and all their counts still has to decide replay. In this first version the numbers of distinct prefixes at epoch 1 differ. The next version removes even that discrepancy.

### 5. Size

There are $2^k\le2(u+c)$ selector leaves. Each tag uses four inspections and 31 nodes when fully expanded. A no-test reversal adds one test along a path and stays within 63 nodes, as does a universal selector. A clause needs one marker test, at most three different variables and at most five tag copies. Remove repeated literals and handle tautologies directly. The node count including selectors is at most $64\cdot2^k-1+96c\le128u+224c-1$. Each path tests a label at most once, using at most $k+8\le\lceil\log_2 J\rceil+7$ labels since $J\ge2(u+c+1)$. This counts the written tree with no sharing. Numeric indices take logarithmic space. The explicit tape grows linearly in J at each fixed preview.

## A second realization by one discarded zero

Use [the same change as the six-job test](zero.md). Register W at wall 1 and R after 1, followed by all jobs from position 3 onward at their original active coordinates. Cut off W and R after service at 2. Give **both** sides one optional slot at 2, none at 1, and the identical remaining opportunities. At active 1 with wall zero, H reads the wall and V gets the stored zero. There is no service or intervention before the mandatory look at active 2, wall 3. Keep the wall at 3 thereafter. The projected target is zero. H clamps it to 1 and gives it a fresh ticket behind R. On V, W is due at zero and comes first. A first delivery thus records R on H and W on V. The other job retires without running. Use R as the marker and W as the switch. Every later bit is unchanged.

In a grammar requiring a look at every epoch, encode V's first slotless epoch at (0,0), H's at (1,0). This omits an unobserved intermediate active position on V. It leaves the deadlines, unresolved W and boundary exactly as in the bypass. The ordinal of every later job and the total horizon are unchanged. The physical preparations can both pass through active 1 as in the [controller check](../reproduction/theory/45A/zero.mjs).

Each complete word corresponds bijectively to its old word by moving the first free bit on H from 1 to 2. The indicator of the first delivery on each side determines the same marker or switch as before. These two bits are fixed before any assignment disclosure. All consequential gaps after 2 retain their size. The positive strategy always skips V's first slot. The converse again fixes the H marker, and the comparison of unequal tags is unchanged. All verdict-set histories agree with their original versions because every prefix before y allows ABC. The two word domains now coincide and every prefix at a given depth has the same number of legal extensions. Thus the histograms of **distinct truncated prefixes** also agree at each cut, by division by that number. Actual verdicts at a prescribed count word can still differ.

This second reduction uses the growing mathematical projection model with exact integer time. The mapping to real controllers is subject to the fixed resource and provider assumptions. The finite JavaScript package is not a family of unbounded input sizes.

## Reproduction

Use the top directory of this archive.

~~~sh
python3 -B reproduction/theory/45A/hard45.py AE '[[-1,2],[1,-2]]'
python3 -B reproduction/theory/45A/hard45.py EA '[[-1,2],[1,-2]]' --spacing 3 --discarded-zero
python3 -B reproduction/theory/45A/checkhard.py
~~~

The first example can match at zero preview. The second cannot match with two ticks of preview. The [receipt](../reproduction/theory/45A/hard.txt) records comparisons with direct Boolean evaluation and the [residual-tree game](../reproduction/theory/44B/bitgame.py) on serialized inputs. The first three selected examples also use the [raw mask interpreter](../reproduction/theory/40/truth/raw_oracle.py) for both encodings at zero preview. Sorting both timing blocks in the same direction makes the false formula $\forall x\,(x)$ replayable without changing the histogram. This negative control demonstrates the role of opposite orders.

The literature comparison and construction review limit the claim to this representation. An expanded chronological tree still admits polynomial backward induction. Class separation and practical solver advantage remain unestablished.
