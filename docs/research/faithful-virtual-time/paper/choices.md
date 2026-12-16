# Which choices must remain possible together?

*Technical note to [What a Virtual Clock Must Preserve](article.md)*

Suppose an instrument could tell us after each epoch exactly which final answers a program could still give. For every legal sequence of delivery counts, we keep the reports in order. We even count how often each sequence of reports occurs. Could we now decide whether a simulator can always choose in time?

For a yes-or-no decision, a small part of this record suffices. With three answers, two identically reported experiments can each defeat the other. When every sequence of binary choices is legal and replies are immediate, four choices are necessary and sufficient for such a failure. If skipping the first delivery leaves identical continuations, the minimum rises to five. The five-choice clock example fails in just one direction. The decisive information is which later alternatives can survive the same earlier choice.

## The reply is due before the next disclosure

Fix a horizon of $T$ epochs. A known experiment consists of a nonempty finite set of legal words $x=(x_1,\ldots,x_T)$ and a verdict for each word. The symbol $x_t$ counts callbacks delivered in epoch $t$, including zero. The calendar, preparation and deterministic client together specify this experiment. Each side can have its own legal words and verdict function. Keep only prefixes admitting legal completions.

At epoch $t$ the reference $H$ discloses its count. The simulator chooses the count on $V$ irrevocably. It sees all past disclosures, knows both experiments and controls its own service. There are no other hidden moves. With integer preview $\delta\ge 0$ it sees the reference through $\min(T,t+\delta)$ before replying. Unless specified, preview is zero. Only the two terminal verdicts must agree. The paths of delivery may differ.

Write $H\preceq V$ if **one strategy** on $V$ matches every legal reference word at zero preview. Equivalently, a verdict-preserving map sends legal $H$ words to legal $V$ words, preserving agreement through each prefix length. A strategy induces such a map. Conversely, to reply to a prefix, apply the map to any legal completion. All completions give the same reply so far. Identity and composition make this relation a preorder.

Experiments have the same *type* if each can match the other. Replacing either side by an experiment of the same type preserves the answer to every comparison, by composition. Conversely, if no comparison changes, use each of the two experiments in turn as its own comparator. They must match each other. Thus types distinguish exactly what must survive for all these comparisons. For a particular safety requirement, fewer distinctions may matter.

The quantifiers matter. [Strong observational refinement, Definition 3.4](https://drops.dagstuhl.de/storage/00lipics/lipics-vol243-concur2022/LIPIcs.CONCUR.2022.31/LIPIcs.CONCUR.2022.31.pdf#page=6) asks, for every program and every admitted deterministic scheduler on one side, for a scheduler on the other side giving the same projected traces. Here we fix a client and ask for one response policy against every legal input word. The simulator sees the disclosed counts. Only its terminal verdict must match. Even a win with zero preview gives no general license to replace a clock in other programs.

## Two verdicts and one time

For a viable prefix $p$, let $C(p)$ be the set of verdicts among its legal completions. A nonconstant binary experiment $S$ has a **last split** $d_S$, the least depth at which every prefix has a singleton set. Equivalently, $d_S$ is the latest epoch at which two words ending in different verdicts can first differ. Indeed, some such words agree through $d_S-1$, and none agree through $d_S$. The program may report its verdict later.

**Binary classification.** With two named verdicts there are exactly $T+2$ types. On full binary words the zero-preview hierarchy specializes the [clopen levels of Motto Ros and Schlicht, p. 27](https://arxiv.org/pdf/1302.1356#page=27). If both experiments attain both verdicts, the minimum preview is

$$
\delta_*=\max(0,d_H-d_V).
$$

**Proof.** If $d_V+\delta<d_H$, take a reference pair splitting at $d_H$. The simulator must give identical replies through $d_V$, by which time it has fixed its own verdict. It loses on one continuation. Conversely, fix two virtual words of opposite verdicts splitting at $d_V$. Send their common prefix. If $d_V+\delta\ge d_H$, the reference verdict is known before the next reply. Complete the corresponding virtual word.

At zero preview this gives $H\preceq V$ exactly when $d_H\le d_V$ for nonconstant experiments. Each constant can be matched precisely where its verdict is attainable. This gives two incomparable constants and a chain of at most $T$ nonconstant types. To attain any split $i$, offer a single optional opportunity at $i$ to a job due there and ask whether it ran. This also covers $T=1$. At $T=0$ only constants occur. $\square$

Even the client, opportunities and service promise can stay fixed for $T\ge2$. Take one opportunity per epoch with unit readings. Job $J_i$ retires after service at $i$. Each job must run by the epoch after eligibility if its cutoff extends through that deadline. Ask at $T$ whether any job ran.

* All jobs due at $T+1$ give constant no.
* Move only $J_2$ to 1. It must run by 2, giving constant yes.
* From the all-late preparation move only $J_i$ to $i$. Its cutoff falls before its service deadline, so it can run exactly at $i$ or be absent. This gives split $i$.

To see the connection with [Selivanov's synchronous game, proof of Proposition 2](https://arxiv.org/pdf/2104.10358#page=6), ignore the tail of an infinite binary word after $T$. The set giving either verdict is both open and closed because a finite prefix decides membership. In the usual prefix metric, preserving agreement at every depth means never increasing distance. Allowing preview $\delta$ shifts the disclosure needed for a reply at depth $t$ to depth $\min(T,t+\delta)$.

For a partial binary domain, keep the input up to its first impossible symbol, discard that symbol and complete the last viable prefix in a fixed legal way. This preserves agreement through every depth and fixes legal words. Applying these maps to inputs or outputs gives the two directions of the reduction to full domains. The determining depth is unchanged because the original witnessing pair remains legal and completion preserves shared prefixes. Frequencies can change. The calendar computation derives the split and witnesses from priority and an explicit client tree without listing all legal words.

## What a histogram forgets

For each **distinct legal count word** $x$, keep one sequence

$$
L(x)=\big(C(\epsilon),C(x_{1:1}),\ldots,C(x_{1:T})\big).
$$

Here $\epsilon$ is the empty prefix and $x_{1:t}$ comprises the first $t$ symbols. The final set gives the verdict. The histogram gives the multiplicity of every such sequence. It forgets which specific count prefix led to each report. Keeping that association through depth $T$ would give the entire verdict table. Different service attempts producing the same word count once. These are exact counts over a fixed tree. Sampling runs can miss a viable continuation and thereby change even the sets assigned to observed prefixes. The frequencies carry no assumption about a host's probability law.

In transition-system terms, give every internal edge the same epoch action and append the verdict as a final action. With $r$ epochs left, the possible future traces are the strings of up to $r$ epoch actions and the strings of exactly $r$ followed by a letter in $C(p)$. Hence ignoring multiplicities gives [possible futures trace semantics, Definition 4.29](https://lmcs.episciences.org/983/pdf#page=31) on these trees.

### Four choices suffice

Use the full domain of binary count words. In $(U,V)$ the next bit chooses $U$ on zero and $V$ on one. Write $AB$ for $(A,B)$ when the children are letters. The following three depth-two trees all have the same available letters at the root.

| Tree | Next bit 0 | Next bit 1 |
|---|---|---|
| $X$ | $AB$ | $AC$ |
| $Y$ | $AB$ | $BC$ |
| $Z$ | $AC$ | $BC$ |

They are pairwise incomparable. From any row the reference can choose a pair absent on another row. Once the simulator has chosen its pair, demand the letter it lost. Each argument of this form defeats any proposed deterministic strategy by selecting a fixed legal reference continuation using that strategy's known responses.

Now compare the depth-four trees

$$
F=((X,X),(Y,Z)),\qquad G=((X,Y),(X,Z)).
$$

Both have two copies of $X$, one of $Y$ and one of $Z$. All three letters survive the first two bits. The third bit leaves a pair and the fourth selects its letter. Each endpoint occurs three times through $AB$, three through $AC$ and twice through $BC$. Both histograms therefore agree. On $F$ the first bit can retain $Y$ and $Z$ together. Neither half of $G$ can answer both. Conversely, $G$ can retain $X$ and $Y$ together, which neither half of $F$ can answer. Neither experiment can match the other.

### Why three choices cannot suffice

With at most three named verdicts and a full binary domain, equal histograms imply mutual matching through depth three. For one or two attainable letters the records already determine the binary type. They give the attainable letters and the first depth with only singleton sets across every record. At depth one the available letters suffice. At depth two each first-cut set occurs once for each of its two completions. Dividing the frequencies by two recovers the child sets with multiplicity, hence the two child types up to order.

At depth three, if the two first-cut sets differ, group the records by that set to recover each child's histogram. Apply the depth-two result. Otherwise both first-cut sets must contain all three letters. At depth two, division by two now gives four sets, each a pair or singleton. Their grouping into siblings must give all three letters in each group.

* A singleton forces its complementary pair as partner. This leaves the other two sets together.
* If all four are pairs, some pair repeats. The two copies must be in separate groups. The remaining partners therefore determine the grouping up to order.

Thus the two child types can again be recovered. Four freely chosen bits are necessary and sufficient.

### Why a common first skip costs one more choice

Suppose that skipping at the first epoch gives the identical continuation on both sides. Strip the common root set from every record and subtract the records accounted for by the skip. The other child histograms agree. At total depth at most four those children match each other by the preceding proof. Copying the first bit suffices.

At depth five, $H=(G,F)$ and $V=(G,G)$ have equal histograms and share the skip subtree. The simulator on $V$ cannot answer a reference choice of $F$. In reverse, skip first on $H$ and copy the remaining bits. This failure is **one-way**. For failure in both directions take $(K,F)$ and $(K,G)$ with $K$ the depth-four constant $A$ tree. Neither three-letter child can be answered by $K$ or by the opposite three-letter child. The shared $K$ contributes the same records on both sides.

The **one-way** example is realized by [six callbacks on two injected JavaScript controllers](zero.md). Start at active and wall zero. Read the wall. Register expiry $W$ at wall 1 and retry $R$ after 1. Register four more callbacks due at active times 3 through 6. With service withheld at active 1 and wall 0, compare a real wall look on $H$ with a hypothetical wrapper returning a stored zero on $V$. At active 2, wall 3, both clocks look. Under the [projection rule](calendar.md), the wall target projects to $2-(3-1)=0$. The preceding look sets a lower bound on this deadline. The real look at active 1 clamps it to 1 with a newer ticket than $R$. The bypass leaves it at zero. The earlier deadline wins, with older tickets first on a tie. Offering service delivers $R$ on $H$ and $W$ on $V$. Retire both after this one opportunity. Keep the wall at 3. At each subsequent due time offer one opportunity and retire the due job. Each opportunity can be skipped.

The client here uses $F$ if $R$ ran and $G$ otherwise. The last four delivery bits select its letter. This changes the original retry test, which withdrew R conditionally and reported whether R ran. All 32 words occur on both sides. In fact the words 10110 and 11010 exchange $A$ and $B$ between the two clocks. Every other word gives the same verdict on both. With one epoch of preview, the simulator sees bit 3 before replying in epoch 2. On a reference delivery in epoch 1 exchange bits 2 and 3 to move from $F$ to the same entry of $G$. Otherwise copy them. In both cases copy bits 4 and 5. Its minimum preview is therefore one.

The [alternative realization](public45.md) uses only active delays and unit readings. Each of the six jobs is due and retires at its own epoch. Move the first opportunity from 1 to 2 and keep the last four. Only delivery of job 1 selects $F$. A missing slot contributes a forced zero. All three letters remain possible at both cuts. Put the later four jobs and slots at $2+jD$ for $j=1,\ldots,4$ and any positive integer $D$. The intervening epochs have no choices and repeat the current set in both records. With preview below $D$, each of the four replies precedes disclosure of any later free bit. Preview $D$ lets the simulator choose the required row as above. Equal records thus coexist with arbitrarily large preview requirements, measured in disclosure epochs.

## How many types can share a histogram?

For three verdicts and at most one optional delivery per epoch, the total number of types and the largest family of pairwise incomparable types sharing a single histogram **both grow as**

$$
2^{\Theta(2^T)}.
$$

Even counting distinct prefixes that give each truncated record at every depth leaves this lower bound intact.

### The recursive comparison

Let $P_t(k,b)$ be the ordered set of types with $t$ epochs left, $k$ named verdicts and at most $b$ distinct viable next counts per prefix, where $b\ge2$. For $A\subseteq P_t$ write $\downarrow A$ for all types below or equal to some member of $A$. Then $P_0$ consists of $k$ incomparable letters and

$$
P_{t+1}=\{\downarrow A:A\subseteq P_t,\ 1\le |A|\le b\},
$$

ordered by inclusion. The bound is on the number of generators. A generated set can be larger.

**Proof.** For every disclosed reference child, some virtual child must match it for the remaining epochs. This condition suffices because even when two reference children receive the same reply, the simulator remembers which child was disclosed. It may use different continuations. This is precisely inclusion of the generated sets. Every allowed selection of children gives a tree. Only maximal generators matter. This is [ordinary simulation by downward-closed sets, p. 36:8](https://drops.dagstuhl.de/storage/00lipics/lipics-vol140-concur2019/LIPIcs.CONCUR.2019.36/LIPIcs.CONCUR.2019.36.pdf#page=8) for the single internal action above.

Repeat subtrees to fill out $b$ children everywhere. This preserves type but may change frequencies. Use unit readings, with $b-1$ jobs due and retiring at each epoch in fixed priority order and $b-1$ optional service slots there. All counts from 0 to $b-1$ are possible. At the end the client can recover each count by inspecting which jobs ran. Any complete verdict table can therefore be realized, and the number of types is at most $k^{b^T}$. $\square$

### Four seeds and a way to keep doubling the exponent

Take $b=2$. In each row the first three bits select a depth-two tree and the final two bits traverse it.

| Seed | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---|---|---|---|---|---|---|---|---|
| 1 | X | X | Y | Z | Y | Y | Y | Z |
| 2 | X | Y | X | Y | Y | Z | Y | Z |
| 3 | X | Y | Y | Y | X | Y | Z | Z |
| 4 | X | Z | X | Z | Y | Y | Y | Y |

Each seed has two $X$, four $Y$ and two $Z$. The available set remains $ABC$ through depth three. Through $AB,AC,BC$ respectively there are six, four and six records **per endpoint**.

To check incomparability, abbreviate the depth-three types $(X,X),(Y,Y),(Z,Z)$ by $x,y,z$ and $(X,Y),(Y,Z),(X,Z)$ by $p,q,r$. They compare by inclusion of their constituent sets of rows. Brackets list the maximal generators of **one** depth-four child. Removing dominated children at both levels gives the following table.

| Seed | Maximal children of the root |
|---|---|
| 1 | $[x,q]$ |
| 2 | $[p]$, $[q]$ |
| 3 | $[p,z]$ |
| 4 | $[r]$, $[y]$ |

For example, the second half of seed 1 gives $[y,q]=[q]$ since $y$ lies below $q$. Its first half already covers this child. Only seed 1 offers $x$ and $q$ under one child. Only seed 2 offers both $p$ and $q$, even allowing different children. Only seed 3 offers $p$ together with $z$. Only seed 4 offers $r$. This proves all twelve failures of comparison.

From a family of $w_t$ pairwise incomparable types take every unordered pair of distinct members as children of a new root. Comparison requires containment of the pairs, hence equality. Each histogram doubles all its frequencies and prepends $ABC$ to each record. Consequently

$$
w_5=4,\qquad w_{t+1}=\binom{w_t}{2}\ge 3w_t^2/8,\qquad
\log_2 w_T\ge 2^{T-5}\log_2(3/2)+\log_2(8/3).
$$

Together with the upper bound $3^{2^T}$ this proves the claim. Each depth-$t$ prefix has $2^{T-t}$ completions, so division recovers counts of distinct prefixes from the truncated records.

The binary verdict classification takes $\lceil\log_2(T+2)\rceil$ bits for a fixed-width type identifier. Here the worst case takes $\Theta(2^T)$ bits even given the histogram. One can index each type by its least full table under a fixed ordering. This counts distinguishable experiments. It says nothing about the working memory required to play one game.

### What is allowed to grow?

The construction uses $T$ jobs and varying terminal clients. For a **single client per horizon** $T\ge6$, reserve a default member $D$ from the family at height $T-1$. Add one initial optional slot with a selector job for each other member. All selectors retire after epoch 1. Vary only their delays so exactly the chosen selector $U$ is due at 1 and all others after $T$. A fixed terminal tree checks which selector ran and applies its table to the remaining bits, defaulting to $D$ after a skip. The pairs $\{D,U\}$ remain incomparable with identical histograms. Losing one epoch and one member preserves the order of growth. The number of jobs and client nodes can grow doubly exponentially.

For fixed $b\ge2$ the order becomes $2^{\Theta_b(b^T)}$. Grow the binary family until $w>b^2$, then take all $b$-element subsets as children. The same proof preserves incomparability and multiplies all frequencies by $b$. Since $\binom{w}{b}\ge(w/b)^b$ by comparing factors, each step multiplies $\log w-b\log(b)/(b-1)$ by at least $b$. This quantity starts positive. The upper bound is $3^{b^T}$.

With unrestricted finite capacity, put $E_0=2$ and $E_{i+1}=2^{E_i}$. The recursion gives at most $E_{T+1}$ types. Taking all middle-sized subsets gives widths 4, 6 and 20 at heights 5, 6 and 7. For $w\ge6$ the largest binomial coefficient is at least $2^w/(w+1)\ge2^{w/2}$. Since $20\ge4E_1$ and $2^{2E_i}\ge4E_{i+1}$, the width reaches at least $4E_{T-6}$ for $T\ge7$. This tower bound spends a growing number of service slots per epoch.

## Can matching stay hard when the records agree?

Type counts alone give no computational lower bound. A full chronological tree admits polynomial backward induction by comparing pairs of nodes. A calendar and a terminal program can describe a much larger chronological tree.

**Decision theorem.** For every fixed integer preview $\delta\ge0$, deciding whether $V$ matches $H$ is PSPACE-complete even with the same six positive records and multiplicities on both sides. The input supplies explicit integer readings, jobs, at most one optional slot per epoch and a common terminal inspection tree. Each inspection asks whether a given job ran. There are no later registrations or client interventions. With $J$ jobs, a path tests at most $\lceil\log_2 J\rceil+7$ labels, each once. The result holds under either of two separate restrictions.

* Move one opportunity by one epoch. All readings agree.
* Change only the active sample in a preparatory epoch without service, from 1 to 0 at wall 0. Both tapes make every mandatory look. This encodes a bypassed wall read and preserves the entire domain of count words.

**Membership.** Traverse the game depth first, retaining partial words. At each disclosure require success for every viable reference child, processing initial disclosures in order and handling ties before the virtual reply. At each reply require success for some viable virtual child. A separate search for a legal completion tests viability. Evaluate the tree at the end. Histories, counters and recursion depth take polynomial space in the explicit input.

Even the promise can be checked in that space. Enumerate candidate sequences of nonempty subsets of $ABC$. For each sequence enumerate complete binary count words on each side, counting legal matches. At any prefix find the available letters by scanning completions with three flags. Each counter needs at most $T+1$ bits. Compare frequencies and check the six positive records without storing a histogram.

### Encode a quantified formula

The simulator must commit to an assignment before the reference chooses what to check. We need a failed check to defeat the simulator while leaving the same verdicts available in the same frequencies. The order in which two bits are chosen will do this.

Reduce from [truth of prenex quantified 3-CNF, Theorem 12.5](https://www.cs.toronto.edu/~vassos/teaching/c63/handouts/3CNF-TQBF.pdf#page=1). Use $n$ variables, $u$ universal variables and $c\ge1$ clauses of one to three literals. Replace an empty conjunction by $\exists x\,(x)$ and a formula containing an empty clause by $\forall x\,(x)$. Put

$$
k=\lceil\log_2(u+c+1)\rceil,\qquad m=2u+c+1.
$$

Use one active-delay job per indicated position, due and retiring there, with unit readings. A slot offers a free bit. Without one the bit is zero. No jobs compete in this construction. Only $H$ has a slot at epoch 1, the **marker**. Only $V$ has one at 2, the **switch**. All later job positions have slots on both sides. Separate consecutive positions from 2 onward by $\delta+1$ epochs, leaving intermediate epochs empty. At every job position from 2 onward the next free reference bit lies beyond preview.

On both sides provide $n$ assignment bits in quantifier order and then $k$ selector bits, most significant first. Each side uses its own bits to choose a tag $i$ from 0 to $m-1$.

* Selector $j$ for $1\le j\le u$ gives $2j-1$ or $2j$ according as the $j$th universal bit is zero or one.
* Selector $u+j$ for clause $j$ gives $2u+j$ if the marker is one or that clause is locally true. Otherwise it gives zero.
* Every other code, including zero, gives zero. On these codes alone, a switch value of one reverses the final letter choice.

Both sides then receive these free bits in the indicated order.

$$
a_0,\ldots,a_{m-1},\quad b_{m-1},\ldots,b_0,\quad y,z.
$$

For tag $i$, sums $a_i+b_i$ of 0, 1 and 2 select $X,Y,Z$ respectively. Bit $y$ chooses the pair, then $z$ chooses the letter, subject to reversal. All inspections can wait until the end.

### Why the opposite orders force the same tag

Suppose $H$ has tag $i$ and $V$ has tag $j$.

* If $j<i$, the simulator commits to $a_j$ before seeing $a_i$. A zero rules out $Z$, so the reference takes $a_i=b_i=1$. A one rules out $X$, so it takes both zero.
* If $j>i$, both simulator bits for its sum are fixed before disclosure of $b_i$. The reference still has two possible sums with its disclosed $a_i$. Choose one different from the virtual sum.
* If $j=i$, copy the two relevant bits and $y$. At $z$ compensate for any difference of reversal flags.

Unequal sums lose by the missing pair argument for $X,Y,Z$. Reversal leaves both endpoints available. As before, the defeating word can be chosen for each proposed strategy.

For a true formula, if the marker is skipped, skip the switch and copy all later counts. If the marker is set, skip the switch, copy each universal bit and play a winning formula strategy for the existential bits. Copy the selector. Every clause holds, hence the tags agree for every challenge.

Conversely fix the reference marker to one and its existential bits to zero. Let the universal bits vary. The virtual assignment is complete before the first selector bit is disclosed. A disagreement on a universal bit can be challenged by selecting that variable. **No** virtual selector can produce its required tag. A false virtual clause is exposed in the same way since the reference marker supplies its tag and the virtual marker is zero. Thus all universal bits agree and every clause holds. The simulator's existential choices see no later universal bits, so they give a winning formula strategy.

### Check the promises and the input size

All three letters survive through every prefix before $y$ because every row offers all three. The pair chosen at $y$ remains available until $z$ selects a letter. For each fixed assignment, selector and initial choice, vary $a_i,b_i,y,z$. The rows have weights 1, 2 and 1 before $y,z$. This gives three occurrences per endpoint through $AB$, two through $AC$ and three through $BC$. Reversal permutes these occurrences. There are $J=2+n+k+2m+2$ jobs with one missing slot per side. Summing over the other free bits gives multiplicities

$$
(3,2,3)\,2^{J-5}
$$

per endpoint of the respective pairs, independent of truth. Every nonconstant binary grouping has last split at the final epoch on both sides because some pair crosses the grouping.

The selector has $2^k\le2(u+c)$ leaves. A tag needs four inspections and 31 nodes fully expanded. A universal or switch test with two tag copies uses 63 nodes. A clause needs the marker and at most three variable tests in succession, with at most five tag copies. Remove repeated literals and handle tautologies directly. Including selectors the total is at most $64\cdot2^k-1+96c\le128u+224c-1$. Paths use at most $k+8\le\lceil\log_2 J\rceil+7$ distinct tests since $J\ge2(u+c+1)$. The calendar has linearly many epochs in $J$ at fixed preview. Indices take logarithmically many bits.

### Keep every opportunity fixed

Replace the first two jobs by $W,R$ from the discarded-zero example. Give both sides just one initial slot at 2. Receipt of $R$ is the marker and receipt of $W$ the switch. In an encoding requiring a look at each epoch, the slotless first epoch reads active and wall $(1,0)$ on $H$ and $(0,0)$ on $V$. The latter repeats the initial look. The encoded active sample differs, and no compulsory look is deleted. This represents the bypass because no service or obligation intervenes, W remains unresolved and the repeated look leaves the boundary at zero. Both then read $(2,3)$, with wall fixed at 3 thereafter. Retire $W,R$ after this sole shared opportunity for the two jobs. Keep every later job and service position unchanged.

The first free bit moves from 1 to 2 on $H$. At epoch 2, a delivery on $H$ sets only the marker and a delivery on $V$ sets only the switch. The reference discloses through $\min(T,2+\delta)$ before the virtual reply at 2. The first assignment bit at $2+\delta+1$ is still hidden. The strategy for a true formula always skips the switch. The converse still fixes the marker before any assignment bit. The proof and frequencies stand. The count domains now coincide, with equal extension counts at each depth, so the truncated prefix histograms agree too. $\square$

The [full reduction](complexity.md) uses growing integer calendars. Fixed implementations have resource and provider limits. PSPACE-completeness for other succinct simulation problems has precedents, including [Brenguier, Göller and Sankur, Theorem 8](https://www.informatik.uni-leipzig.de/kr/research/papers/2012/BrGoSa-CONCUR12.pdf#page=13). The literature comparison leaves priority for the restricted statements open.

## Reproduce the checks

The recorded environment used Python 3.14.4, Node 24.16.0 and the pinned JavaScript checkout. From the archive root run

~~~sh
python3 -B reproduction/theory/45A/types45.py
python3 -B reproduction/theory/45A/sharp.py
python3 -B reproduction/theory/45A/public45.py
python3 -B reproduction/theory/45A/zero.py
python3 -B reproduction/theory/45A/checkhard.py
python3 -B reproduction/theory/49/boundaries.py
~~~

* The [boundary tests](../reproduction/theory/49/boundaries.py) compare inherited and new promises, recheck the slot criterion, distinguish one-way and two-way failures with a common skip, and check the marker, switch and first assignment times. [Results](../reproduction/theory/49/boundaries.txt).
* The [counting proof](classes.md) and [enumeration](../reproduction/theory/45A/types.txt) give 3, 6, 15, 54 and 483 three-verdict types at binary depths 0 through 4. The [minimality proof](sharp.md) has [small-tree and spacing checks](../reproduction/theory/45A/sharp.txt).
* [Moved opportunity](../reproduction/theory/45A/public45.txt) and [discarded zero](../reproduction/theory/45A/zero.txt) cover 256 injected executions across two controller profiles. Two terminal rules interpret each log. The second reverses the final choice on delivery of job 2 in the moved case or $W$ in the wall case.
* The [translator](../reproduction/theory/45A/hard45.py) and [comparison record](../reproduction/theory/45A/hard.txt) cover 2,958 grid cases and 32 selected comparisons with overlap. Three examples also checked both encodings by direct enumeration at zero preview. Making both bit orders increasing made the false formula $\forall x\,(x)$ replayable with unchanged frequencies.

These are internal checks of constructed experiments. They establish neither how often applications need these distinctions nor a performance advantage for any solver.
