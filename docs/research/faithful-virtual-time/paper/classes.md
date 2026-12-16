# What can be forgotten when the only obligation is a final answer?

[Checks](../reproduction/theory/45A/types45.py) · [Receipt](../reproduction/theory/45A/types.txt)

## Which experiments count as the same?

Fix the horizon $T$ and named terminal verdicts. A feasible experiment supplies a nonempty finite language of length-$T$ delivery-count words. Each word determines its verdict. Keep only prefixes with legal completions. At epoch $t$ the reference discloses its count before the simulator chooses the virtual count. The models are known. All past disclosures can be read again, the simulator controls its own legal service, and there are no extra hidden choices. Matching requires equality of terminal verdicts alone. These are the zero-preview rules throughout this note.

Write $H\preceq V$ if a single strategy on V matches every legal H word. Equivalently there is a verdict-preserving map from H words to V words which preserves agreement through each prefix length. Apply the strategy to obtain the map. Conversely, at each prefix use the output through that depth on any legal completion of that prefix. The prefix condition makes the output well defined. Identities and composition give a preorder.

Two experiments have the same **type** when they match in both directions. Then replacing one by the other preserves every zero-preview comparison on either side, by composition. Conversely, if comparisons never change, use the experiments themselves as comparators. This is the coarsest classification for that question. A particular safety requirement can need much less.

A type classifies a whole experiment at a specified cut, including the client and its remaining interventions. It need not encode its clock state, callback order, truth table on prescribed schedules, execution probabilities or online working space. Retaining a type alone does not implement a strategy. The [serial equivalence](article.md) asks for responses to all future serial experiments. Its richer distinctions are consistent with these results.

## Theorem 45A.1 · Exactly T + 2 binary types

With two named verdicts, there are two constant types. All other experiments attain both verdicts. Such an experiment has one invariant $d$, the first depth at which every viable prefix determines the verdict. Equivalently this is the latest first disagreement between two count words with different verdicts. For two nonconstant experiments,

$$
H\preceq V \quad\Longleftrightarrow\quad d_H\le d_V .
$$

A later reference split would force a common virtual prefix through the point where it fixes the answer. Conversely choose a virtual pair that splits at $d_V$. Follow its common prefix and then, after the reference disclosure at $d_V$, take the correct continuation. This is 44A.1 at zero preview. A constant maps to any experiment attaining its letter. A nonconstant cannot map to a constant. The constants are incomparable. This proves the upper bound and necessity of distinguishing all the listed types. It specializes the classical binary result.

**Sharpness.** One optional opportunity at a chosen epoch, one job eligible only there, and the question “did it run?” realize any $d\in\{1,\ldots,T\}$. Constants are immediate. A stronger construction fixes the client, all opportunities, cutoffs and promise for each $T\ge2$ and varies only the registered delays.

* Offer one opportunity per epoch with unit readings. Job $J_i$ retires after epoch i. A job must run within **one** epoch of eligibility if its cutoff extends through that deadline. Ask at T whether any job ran.
* All jobs due at $T+1$ give constant no. Moving only $J_2$ to 1 gives constant yes because its deadline at 2 binds.
* Starting from the all-late preparation, move only $J_i$ to i. It can run exactly there or be absent. Its deadline falls after its cutoff. The split is i.

At $T=0$ only constants occur. For $T=1$ the general count still holds. The minimum length of a fixed-width identifier for these types is $\lceil\log_2(T+2)\rceil$ bits, with the horizon, question and verdict names fixed. This counts descriptions, with no charge for computing one.

## Lemma 45A.2 · Exact recurrence for larger alphabets

Let $P_t(k,b)$ be the ordered set of types for $t$ remaining epochs, k possible verdict names and at most b distinct viable next counts at a node. Use $b\ge2$. Write $\downarrow A$ for the set of all types below or equal to at least one member of A. Then

$$
P_0=\{\text{k incomparable letters}\},\qquad
P_{t+1}=\{\downarrow A : A\subseteq P_t,\ 1\le |A|\le b\},
$$

with duplicate sets removed and order given by inclusion. This is ordinary simulation in a finite layered setting.

Indeed, every reference child must have a virtual child that can match it. The simulator sees which reference count occurred. It can use different continuations on different branches, including when it sent the same count back. Thus the root comparison is inclusion of the two generated downsets. Conversely any permitted nonempty selection of children yields such a tree. Keeping only maximal child types removes exactly the redundancy in this representation. No edge label on the virtual side is required to equal the reference count.

**Clock realization.** Complete every node to b children by repeating one of its subtrees. This preserves the type. Offer $b-1$ optional slots per epoch and register $b-1$ distinct jobs due and retiring at that epoch, in fixed priority order. Every count from 0 to $b-1$ is freely realizable. Which jobs ran reveals the count. A common clock and an explicit terminal inspection tree for each table of verdicts therefore realize all the types. For $b=2$ this takes one job and one opportunity per epoch. All readings are unit readings. The explicit client can grow exponentially. Repeating children may change frequencies. In the construction below we use complete trees from the start.

## Theorem 45A.3 · Three verdicts with the same observed histories

Let $C(p)$ be the set of verdicts still attainable from a viable prefix p. For each complete legal count word x, form

$$
L(x)=(C(\epsilon),C(x_{1:1}),\ldots,C(x_{1:T})).
$$

Keep the multiset of these sequences, one occurrence per **distinct complete count word**. The last set is a singleton. Different masks producing the same counts give one word. This observation drops the correspondence between a particular count prefix and its successors. It preserves which sequences occur and how many words give each. No sampling measure is assumed.

For three named verdicts and at most one optional opportunity per epoch, the total number of types, and even the largest number of **pairwise incomparable** types with a single common multiset, both have order

$$
\boxed{2^{\Theta(2^T)}} .
$$

The lower bound uses the entire binary word domain on every side. Each calendar uses the same unit readings and one job per epoch. Even if one also counts distinct prefixes giving each truncated sequence at each depth, these counts agree. Divide the number of complete extensions by $2^{T-t}$ at depth t. The upper bound follows from at most $3^{2^T}$ full tables by the lemma.

### A hand-checkable lower bound

A pair such as AB is a node with A and B children. Use the three depth-two trees

$$
X=(AB,AC),\qquad Y=(AB,BC),\qquad Z=(AC,BC).
$$

They are incomparable. For any unequal ordered pair of trees, demand the pair absent from the second tree, then the missing letter. Each still offers all three verdicts at its root.

At depth five the first three bits select one of eight such trees, in binary order. The last two bits select the pair and its letter. Use these four rows.

| Row | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---|---|---|---|---|---|---|---|---|
| 1 | X | X | Y | Z | Y | Y | Y | Z |
| 2 | X | Y | X | Y | Y | Z | Y | Z |
| 3 | X | Y | Y | Y | X | Y | Z | Z |
| 4 | X | Z | X | Z | Y | Y | Y | Y |

Each contains two X, four Y and two Z. Every prefix through the first three bits still offers ABC. Then the histories reduce to a pair and finally a letter. For each endpoint separately, AB occurs six times, AC four and BC six. The six counts sum to 32.

The table below gives a **first reference bit** that defeats either possible first virtual bit. The diagonal permits copying. To check an entry, divide the indicated reference half into two adjacent pairs of X, Y, Z. For each possible virtual half, find a reference pair whose set of symbols is contained in neither virtual pair. Then choose the missing symbol. Incomparability of X, Y and Z finishes the argument.

| H against V | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | – | 0 | 0 | 0 |
| 2 | 0 | – | 1 | 0 |
| 3 | 0 | 1 | – | 0 |
| 4 | 0 | 0 | 0 | – |

For instance, row 2 against row 3 takes the second half YZYZ. The two possible halves on 3 are XYYY and XYZZ. Neither contains an adjacent paired choice with both Y and Z. See also the independent calculation by maximal generators.

**Iteration.** From an antichain of size $w_t$ with the same multiset, choose every unordered pair of distinct members as the children of one new root. A comparison requires containment of the selected pair because the child types are incomparable. Equal sizes force equality. All new histories prepend ABC to the old ones and double the frequencies. Thus

$$
w_5=4,\qquad w_{t+1}=\binom{w_t}{2}.
$$

For $w\ge4$ this is at least $3w^2/8$. Hence $\log_2 w_T\ge 2^{T-5}\log_2(3/2)+\log_2(8/3)$ for $T\ge5$. This proves the claimed order constructively. The count of all possible histograms also shows why once a large antichain exists the common-multiset restriction alone cannot reduce its growth order.

### Can the client stay fixed?

Yes, if the number of registered labels and the client description may grow with the horizon. For each $T\ge6$, use the preceding family at height $T-1$, reserving one member D as the default. Add a first epoch with one optional slot and a selector job for each other member. All selectors retire at 1. Only the selector for a chosen member U is due at 1. All others are due after T. The remaining jobs occupy epochs 2 through T exactly as before. A **single** end-only tree checks which selector ran and applies U's table to the remaining bits, or D's if none ran. This tree and the slots are fixed across preparations at this T.

The resulting roots have children $\{D,U\}$. Distinct choices are incomparable and all retain the same histogram. Losing one epoch and one member leaves the growth order unchanged. This stronger quantifier uses a potentially doubly exponential number of jobs and client nodes. It is a mathematical construction beyond the pinned implementation caps. The original varying-client construction needs only T jobs. The [six-job example](zero.md) shows a fixed client at practical size.

## What if a single opportunity is too restrictive?

For fixed branching bound $b\ge2$ the order for three colors becomes $2^{\Theta_b(b^T)}$. The same full-table upper bound uses $b^T$ leaves. First grow the binary antichain to size strictly above $b^2$. Then use every b-element subset as children. The new width is $\binom{w}{b}\ge(w/b)^b$ by multiplying $(w-j)/(b-j)\ge w/b$. The initial log width is strictly above the fixed point $b\log b/(b-1)$ of the resulting affine log bound. Iterating proves the lower bound. The binary levels can retain their single opportunity per epoch. Subsequent added roots use $b-1$ slots, and each level has the same branching across every word. The equal multiset is preserved.

**With no capacity bound, the double exponential is no longer an upper bound.** Drop the generator cap in the recurrence. With $E_0=2$ and $E_{i+1}=2^{E_i}$ the number of types is at most $E_{T+1}$. For a lower bound take all middle-sized subsets at each iteration. Starting at four members at height five gives six at height six and twenty at height seven. For $w\ge6$ the middle binomial is at least $2^w/(w+1)\ge2^{w/2}$. Starting from $20\ge4E_1$ gives width at least $4E_{T-6}$ for $T\ge7$, since $2^{2E_i}\ge4E_{i+1}$. This is tower growth with height T up to an additive constant. Each step still uses a finite common number of children and a finite explicit client. The construction spends enormous capacity to obtain that result.

## Interpretation

At one opportunity per epoch an exact fixed-length identifier for mutual replay type therefore costs $\Theta(2^T)$ bits in the three-verdict worst case, even given the common histogram. A full table of three-valued answers on binary inputs supplies the upper bound for class identification after extension. If a canonical identifier is required, use the least table of that type. No efficient encoding or computation is implied. This is a count of distinguishable experiments. It gives no time lower bound for a specific algorithm on explicit inputs. The [complexity theorem](complexity.md) addresses that separate representation question.
