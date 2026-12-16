# How short can a misleading record be?

[Counting theorem](classes.md) · [Discarded zero](zero.md) · [Moved slot](public45.md) · [Check](../reproduction/theory/45A/sharp.py) · [Receipt](../reproduction/theory/45A/sharp.txt)

## Theorem 45A.5 · Four free bits, or five with a common skip

Use a full binary count tree of depth T on each side, at most three verdicts, and zero preview. Every bit string is legal. Record, once per complete word, the whole sequence of attainable verdict sets from the empty prefix to the final singleton. Forget which count word gave which record. A reply only owes the final letter.

* Up to depth three, equality of these multisets implies mutual replay. At depth four, equal records permit failure in **both** directions.
* If the subtrees reached by a first zero are identical on both sides, equality implies mutual replay through depth four. Depth five suffices for a one-way failure. It is attained by the [six-job example with the extra wall reading](zero.md).

These are minima in **free binary epochs** under the specified hypotheses. The statement about the second case also holds if the two first-zero subtrees have equal multisets and are mutually matchable. Other promises, partial trees, larger branching factors or richer observations need their own arguments.

### Proof

For a binary verdict set the records give both the possible letters and the first depth with only singleton sets left across all records. Use [45A.1](classes.md) on that alphabet.

Now consider up to three verdicts. At depth one the letters determine the type. At depth two the records give the multiset of sets at the first cut, each repeated twice, hence the two child types up to order. At depth three with three letters at the root, if the sets after the first bit differ, partition the records by that set. This recovers each child's records and the depth-two argument applies.

The only remaining case has ABC after **either** first bit. At depth two recover a multiset of four sets by dividing their observed frequencies by two. Each is a singleton or a pair. They must be grouped into two groups of two so each group has union ABC.

1. If there is a singleton, it must be grouped with its complementary pair. The other two sets go together.
2. Otherwise four pairs use at most three names. A repeated pair must occur once in each group, since two copies in one group could not cover ABC. Thus the two remaining partners specify the same grouping up to order.

Consequently the multiset determines both depth-two child types up to permutation, sufficient for mutual replay. The [small check](../reproduction/theory/45A/sharp.txt) independently compares all 231 depth-three tables up to swapping sibling branches. Three pairs of these tables share records and have equal type.

For the failure at depth four take the trees from the [six-callback decision table](public45.md). In the notation $X=(AB,AC),Y=(AB,BC),Z=(AC,BC)$ write

$$
F=((X,X),(Y,Z)),\qquad G=((X,Y),(X,Z)).
$$

Both use two X, one Y and one Z. Until the third bit all letters remain possible. That bit picks a pair and the last bit picks the letter. The record multiplicities therefore agree. A reference F can retain Y and Z after the first bit. Neither G half can answer both. Conversely a reference G can retain X and Y. Neither F half can answer both. Distinct X, Y and Z are incomparable, proving the two failures.

In the common-skip case, first strip the identical root set from each record. Subtract the multiset contributed by the common skip. The two remaining child multisets agree, so for $T\le4$ those children are mutually matchable by the preceding argument. Copy the first bit and apply the appropriate strategy. Conversely $(G,F)$ cannot be matched by $(G,G)$ because F cannot be matched by G. Their multisets agree and they have a common skip. This gives the depth-five bound. In the switched version of [the zero example](zero.md), the second G on the virtual side swaps the last two leaves in each pair. This preserves its type and multiset.

### Why the size of the preview gap is unbounded

Use the [six-job moved-slot control](public45.md) with the first two epochs unchanged. Put the four remaining jobs and opportunities at $2+L,2+2L,2+3L,2+4L$ for positive integer L, due and retired at their respective epochs on unit readings. Insert no other opportunities. All prefixes keep ABC through the epoch before the pair is chosen. The inserted epochs repeat the same set in each record, preserving equality across calendars.

With preview smaller than L, each of the final four virtual choices sees no later reference bit. The incompatible half of G is forced just as before. With preview L, the virtual side knows which of X, Y and Z is needed at the first of the four choices. Select its column and copy the pair and letter, skipping the switch. Thus the required preview is exactly L with six jobs and five opportunities per side. The reverse direction needs zero. This is a horizon-dependent statement about disclosure epochs. The physical latency of a particular runtime does not enter the proof.
