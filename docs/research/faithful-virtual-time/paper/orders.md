# B · How many runs cover a delayed batch?

[Article](article.md) · [Supplement guide](README.md)

A tester can choose when to deliver an overdue wake. How many such choices will expose every callback order the client can see? With exact arithmetic two runs suffice to cover every possible first label. A client allowed to cancel waits between deliveries can learn a bit per callback. With rounded arithmetic even two wall targets alone can exchange the lead at every successive sample in a long interval.

## One delayed observation

Repeat the same reachable preparation. The active coordinate is $a$, and $C<a$ was the active coordinate of the last wall observation. Every live request has a distinct label. Its ask ticket records its position in the registration order across both lists.

* $D_1,\ldots,D_n$ wait for durations. They are ordered by active deadline $d_i$ and then ticket, with $C<d_i<a$.
* $W_1,\ldots,W_m$ wait for wall targets. They are ordered by target $x_j$ and then ticket. Every target exceeds the greatest wall sample observed so far.

Hold active time at $a$. Allow a single wall observation, with sample $S$ in a nonempty ordered support. Every permitted sample reaches every target. Thus $S$ is also the new wall maximum whenever wall requests remain. Each choice must have a feasible acquisition epoch. For example, the wall can visit the sample values in order while the host withholds service until one selected visit. No earlier visit is observed. The first service admits every surviving wall request. If deletion before service removes the last unresolved ask, service needs no wall sample. Drain the batch one callback at a time with active time fixed. There are no other requests, observations, suspensions, failures or resource limits. Callbacks are inert except for the deletions and stopping rules explicitly introduced below.

Under projection P the candidate key of target $x$ is $q=a-(S-x)$. If $q\le C$, assign deadline $C$ and a fresh ticket newer than all existing tickets, processing these entries in wall list order. Otherwise keep $q$ and the ask ticket. Dispatch in increasing order of deadline and then ticket. Under the alternative policy B, service places the reached group after all due entries, retaining wall list order. Start with exact integer or real arithmetic. Later we change only how the two subtractions are evaluated and which initial coordinates may be used.

The observer sees an ordered word of labels. **Coverage** asks for one legal run per distinct word. **Reproduction** may prescribe a particular sample or epoch. **Regions** are maximal intervals of equal words in the ordered support, including singletons. A word can occupy many regions. A wall path that reverses direction can also revisit a region. None of these choices is guaranteed by an automatic driver that must serve earlier crossings.

## Exact prefixes

**Proposition B1.** For $0\le k\le n+m$ the sharp maximum number of distinct ordered prefixes of length $k$ under P is

$$
B_k=1+\sum_{i=1}^{n}\max\{0,\min(m,k+1-i)\}.
$$

One integer preparation attains all these bounds simultaneously. For two nonempty lists $B_1=2$ and $B_{n+m}=nm+1$. With $k\le\min(n,m)$ the count is $1+k(k+1)/2$. Under B there is just one word, durations followed by walls.

**Proof.** Projection merges two fixed orders. The clamped wall entries form an initial segment of the wall list and all other wall keys exceed $C$. Since $C<d_i$, clamping never changes a comparison with a duration. Consequently $W_j$ beats $D_i$ just when

$$
S>s_{ij}=a+x_j-d_i
\quad\text{or}\quad
S=s_{ij}\ \text{and the wall ask is older}.
$$

This is the pair exchange mechanism of [Russel, Karavelas and Guibas, *Computational Geometry* 38 (2007), §3.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3001684/). Equivalently, rank the scores $-d_i$ and $S-a-x_j$ from largest to smallest with a fixed tie order. For nonnegative weights with $m>0$, use $S-x_1$ in place of $S$ and add $x_1$ to each wall intercept. A common intercept shift then makes all coefficients nonnegative. [Asudeh et al., *On Obtaining Stable Rankings*, PVLDB 12(3), 2018, §§2.2.5 and 3.2](https://www.vldb.org/pvldb/vol12/p237-asudeh.pdf) distinguish ordered prefixes from sets and sweep changes of linear rankings. Here the relevant comparisons have an exact index test.

Two merges agree through position $k$ if and only if all pairs with $i+j-1\le k$ agree. At a first difference the two choices are the surviving heads $D_i$ and $W_j$. Exactly $i+j-2$ labels have already appeared. Conversely a prefix omitting both $D_i$ and $W_j$ has length at most $i+j-2$. Seeing either member resolves their comparison. The criterion follows even when several thresholds coincide.

In increasing sample order each tested comparison changes at most once. A new prefix consumes at least one change, and no changed comparison can revert. Counting tested pairs gives $B_k-1$. To attain the bound, start both sources at zero, register all $x_j=j$ first, then all $d_i=i(m+1)$ as delays from zero. Withhold service to $a=(n+1)(m+1)$ and permit every integer sample from $m$ through $a$. For nonempty lists the thresholds $(n+1-i)(m+1)+j$ are distinct, lie strictly between the endpoints and include equality on the winning side. Each tested pair therefore contributes one change for every prefix that tests it. With either list empty the single order is immediate. ∎

**Selecting runs.** On finite sorted support choose its minimum and the first permitted winning sample of each tested wall comparison that can win. Search at or above the threshold for an older wall ask, strictly above otherwise. Deduplicate positions and keep a witness epoch for each. Every retained position after the minimum changes a tested comparison. No other position does. This proves minimality for the chosen prefix. On a real interval cut out the thresholds as singletons and treat the intervening open intervals and outer endpoints separately. Intersect with the support, obtain a feasible representative for each nonempty piece and merge adjacent equal prefixes. For an arbitrary support this requires a feasibility procedure with witnesses. The finite algorithm makes no assumption that a missing sample can be inserted.

For instance, register wall A at 1, duration B at 3, duration C at 4 and wall D at 2 in that order from zero. Observe at active 5. The samples 2, 3, 4 give **BACD**, **ABCD**, **ABDC**. At 3, A beats B on age while D loses to C on age. Sampling both open sides of that shared threshold misses a legal word.

## Cancellations between callbacks

**Proposition B2.** Fix a deterministic client before varying $S$. It sees only labels and its own past actions, may delete named pending work or close after any delivery, and observes at most $k$ deliveries. Under exact projection the number of distinct resulting histories is bounded by

$$
\min\{nm+1,2^k\}.
$$

A deletion removes an entry and preserves the relative order of survivors. If a wall ask survives until admission, hold its sample fixed. If none survives, the sample is immaterial to the dispatch word. A separately scheduled observation still occurs if prescribed. For example, with one duration and one wall ask, deleting the wall ask before service leaves just the duration for every sample. If at most $b$ entries are deleted, the first $\min(n+m,k+b)$ positions of the inert word suffice for every such client. If deletions are also allowed before first dispatch and $k\ge1$, agreement on that prefix is necessary for agreement across all these clients.

**Proof.** The full order fixes the history by successive filtering. Each observed delivery uses one original position, each deletion skips at most one. To expose a first mismatch at position $t\le k+b$, delete $\max(0,t-k)$ common leaders before service and observe the next $k$ labels or until exhaustion. This converse needs the earlier intervention. If $k=1$, later deletions have no effect on the winner.

At each common history the remaining two lists are determined. If both lists remain nonempty the next comparison of their heads has a single threshold. A lone nonempty list forces its own head. Stopping is determined by the history, including whether work remains. The resulting binary tree has at most $2^k$ leaves, each supported on an interval in the ordered domain by successive intersection. One feasible sample per nonempty leaf is minimal for this client's histories. A coarser final verdict can require fewer. ∎

**How much work must be pending?** For $k\ge1$, put $N=2^k$. To distinguish $N$ histories requires $nm\ge N-1$ by B2, so $n+m\ge2\sqrt{N-1}$. Fewer than $5\sqrt N$ initial entries suffice, with no deletion before first service.

The abstract binary search is the threshold tree of [Littlestone, *Machine Learning* 2 (1988), Example 3, pp. 295–296](https://ai.stanford.edu/~pabbeel/depth_qual/littlestone1988.pdf#page=11). To make each comparison available at the heads, arrange $k$ levels of requests. Register all walls before all durations from zero, put $a=(2k+1)N$ and permit $S=a+w$ for integers $0\le w<N$. At level $g=0,\ldots,k-1$ define

$$
\Delta=N/2^g,\qquad L=2^{\lfloor g/2\rfloor},\qquad
J=2^g/L,\qquad T=2(g+1)N.
$$

Include the deadlines and targets

$$
d_\ell=T-\ell\Delta \quad(0\le\ell<L),\qquad
x_h=T+\Delta/2+hL\Delta\quad(0\le h<J).
$$

Use fresh labels at each level. The deadlines lie in $(T-N,T]$ and the targets in $(T,T+N)$. The levels therefore occur in increasing order in each list. Every deadline lies in $(0,a)$ and every sample reaches all targets.

After $g$ decisions the remaining interval for $w$ is $[z\Delta,(z+1)\Delta)$, with $0\le z<2^g$. Write $z=hL+\ell$ by ordinary mixed radix decomposition, as in [Nathanson, arXiv 1301.6208v2, Theorem 1, equation (1)](https://arxiv.org/pdf/1301.6208v2#page=2) with unit factors omitted. Retain just the indicated pair at this level, deleting competitors after the preceding dispatch. At the root only one pair exists. The wall wins exactly when

$$
w\ge x_h-d_\ell=z\Delta+\Delta/2.
$$

Delete the loser and use the observed half to select the next pair. The successive winner types encode the $k$ bits of $w$. Mutually exclusive histories reuse the same entries. Summing $L+J$ over levels gives $5(2^r-1)$ for $k=2r$ and $7\cdot2^r-5$ for $k=2r+1$, both below $5\sqrt N$. Thus the minimum total grows as $\Theta(2^{k/2})$. This counts initial entries only. The number of deletions, numerical width, optimal constant and joint optimum for prescribed list sizes are separate questions.

**A failed small construction.** To see the role of reachability, take three entries per list, wall asks first from zero. Delete the second wall only if the first two callbacks are a wall then a duration. Measure three deliveries. With targets $(1,2,4)$ or $(1,2,5)$ and deadlines $(1,3,5)$ at $a=10$, that branch requires $0\le S-a<1$. Its proposed third split is respectively 1 or 2, outside the branch. On integer samples from 5 through 14 both trials give seven histories with or without cancellation. Replacing targets by $(1,3,5)$ and deadlines by $(1,4,6)$ gives six inert and seven adaptive histories there. The missing branch needs $S-a<-5$, impossible while reaching 5. Set $a=11$ and permit 5 through 15. Now the splits in units of $S-a$ are 0, then $-3,2$, then $-5,-1,1,4$. All have support on both sides with equality assigned to the wall. The corrected experiment yields seven inert and eight adaptive histories.

## The order of two rounded keys

Keep the single delayed observation, inert callbacks and fixed labels. Allow signed origins when specified. All source readings, targets and fixed deadlines are finite representable inputs. In binary precision $p$ including the leading bit, let $\operatorname{RN}$ round to nearest with ties to even, gradual underflow and overflow to infinity. Evaluate the two subtractions separately in the indicated order.

$$
u=\operatorname{RN}(S-x),\qquad q=\operatorname{RN}(a-u).
$$

Treat both signs of zero as equal. Apply the same clamp and ticket rule to $q$. Infinite negative projections clamp. The Number examples use [ECMAScript 2025, §§6.1.6.1 and 6.1.6.1.7–8](https://tc39.es/ecma262/2025/multipage/ecmascript-data-types-and-values.html#sec-ecmascript-language-types-number-type), with $p=53$. Reassociation or a single rounding changes this model.

Rounding two different times to the same value can turn an ordering decision over to a tie rule, as in [Vicino, Dalle and Wainer, SIMUTools 2014, §3.1.2](https://eudl.eu/pdf/10.4108/icst.simutools.2014.254803). For two distinct targets the exact projections before clamping remain strictly ordered for all samples. Two questions remain. How often can rounded equality occur? How many different words can it reveal?

**Proposition B3.** With two wall targets and no durations, the first label can alternate on all $2^{51}$ successive binary64 values in $[3/4,1)$.

**Proof.** Use milliseconds. Set $h=2^{-53}$, $x=1/16$, $y=x+h/2$. Both targets are representable since the spacing at $x$ is $h/8$. Ask for $y$ before $x$ at active and wall zero. Withhold service to $a=1$ and choose $S=3/4+ih$, $0\le i<2^{51}$ integral. Both exact inner differences are in $[1/2,1)$ with spacing $h$. In units of $h$ they are $M+i$ for $x$ and $M+i-1/2$ for $y$, where $M=11\cdot2^{49}$ is even. The latter rounds to $M+i$ for even $i$, to $M+i-1$ otherwise. This is the dependence on accumulator parity illustrated in [Ahrens, Demmel and Nguyen, ACM TOMS 46(3), 2020, article 22, p. 20, discussion of Algorithm 5.4](https://ethw.org/w/images/a/ae/Demmel_algors_efficient_reproducible_summation.pdf#page=20).

Subtracting from 1 is exact on these positive multiples of $h$ and neither key clamps. Thus the older $y$ wins on even indices by equality, the smaller $x$ on odd indices by strict priority. Two runs cover both words. Every constant region is a singleton. Exact differences or asking for $x$ first yield just one order. ∎

## A signed origin

**Proposition B4.** With precision $p\ge5$ and sufficient exponent range for the displayed powers, input gaps and normal values, $2r$ wall targets can give $2^r$ different complete words with only two possible winners for each integer $1\le r\le p-2$.

**Proof.** Set $h=2^{-p}$, start active and wall at $C=-2^{r+1}$ and serve at $a=0$. For $j=2,\ldots,r+1$ in increasing order ask for $y_j$ before $x_j$, where

$$
\delta_j=2^jh,\qquad x_j=-2^{j-1},\qquad
y_j=x_j+\delta_j/2.
$$

Choose $S=1/2+(1+2b)h$ for integer $0\le b<2^r$. This sample lies strictly between $1/2$ and 1 on the $h$ grid, reaches every target and can be selected with the same preparation. All targets exceed the initial wall value. The step from $x_j$ toward zero is $\delta_j/2$.

Adding a power of two before rounding can extract high bits of a significand. See [Rump, Ogita and Oishi, *Accurate Floating-Point Summation Part I*, SIAM J. Sci. Comput. 31(1), 2008, Algorithm 3.2 and Lemma 3.3, p. 201](https://ogilab.w.waseda.jp/ogita/math/doc/2008_RuOgOi_01.pdf#page=13). Here two such evaluations half a grid step apart expose a bit through ticket order.

Both exact inner differences lie in $[2^{j-1},2^j)$ with spacing $\delta_j$. Indeed their offsets above the left endpoint are $S$ and $S-\delta_j/2$, both in $(0,1)$. Since $\delta_j\le1/2$, the base $2^{j-1}+1/2$ is a grid point. In units of $h$ let $t$ be the residue of $1+2b$ modulo $2^j$. It is odd, excluding both midpoint cases. If $t<2^{j-1}$ the first difference rounds down and subtracting half a step leaves the other in the same cell. If $t>2^{j-1}$ the first rounds up and the other down. These cases give bit $j-2$ of $b$ equal to 0 and 1 respectively, numbering from the least significant bit.

The outer operation is exact negation. Rounded magnitudes in block $j$ lie in $[2^{j-1},2^{j-1}+1]$. These intervals are strictly separated, with all magnitudes below $2^{r+1}$. No clamp occurs. Blocks dispatch in decreasing $j$. In each block the larger target wins exactly for a zero bit. The word therefore reads out all bits, most significant first. Only that first bit affects the winner. ∎

At binary64 precision the construction reaches $r=51$. Exponential growth refers to the family with growing precision and exponent range. The earlier variant adds $1/2$ to both targets in each pair and starts the sample formula at $3/4$. It needs $r\le p-3$ to stay below 1. Its inner offset starts at $1/4$, still a grid point at each scale. Both constructions collapse to one order under exact arithmetic or smaller-first registration within every pair. They require a signed active origin and no negative delays.

## A nonnegative boundary

**Proposition B5.** For binary $p\ge3$ and fixed representable $a>C\ge0$, retain $C<d_i<a$ and require the single sample to reach all $m\ge1$ targets. Samples and targets can be signed. The number of distinct complete words is at most

$$
4m\,[1+m(n+p+1)].
$$

There is one word for $m=0$. The bound allows the alternation in B3 and leaves sharpness and efficient representative selection open.

**Proof.** First allow either sign of $C$. Each rounded wall key is nonincreasing in $S$. Each comparison against a fixed duration changes at most once, since equality uses the same ticket while clamping always beats the duration. At fixed $S$ the keys are nondecreasing in the targets. The clamped prefix is in target and ask order. Each remaining contiguous block of equal keys is in ask order. Treat clamped entries as singleton blocks. The $m-1$ possible cuts between entries therefore give at most $2^{m-1}$ wall orders. Together with at most $nm+1$ cross comparison vectors this gives the general upper bound $(nm+1)2^{m-1}$. If asks respect target order, $nm+1$ alone suffices.

Now assume $C\ge0$. Write $v=S-x$ and $t=a-u$ for the exact intermediate differences. For an unclamped key, $\operatorname{RN}(t)>C$ implies $u<a$ and $0\le v<a$ by monotonicity and representability of $a$. An overflowing inner difference forces clamping. This restriction to $v<a$ excludes the mechanism of B4.

Let $\eta$ be the minimum positive spacing. Denote by $H$ the spacing in the interval between consecutive powers of two containing $a$, using the interval on the right at a power and $\eta$ for subnormal $a$. Put $U=2^{p-1}H$ and $G=\max(H/2,\eta)$. Then $a<2U$ and $a\ge U$ for normal $a$. Split the ordered sample support at changes of the following predicates per target.

* Clamping and each of the $n$ comparisons against durations with the tie rule.
* $t\ge U$.
* $v\ge2^j H$ for $j=1,\ldots,p-1$.

Each changes at most once, giving at most $1+m(n+p+1)$ pieces, including possible singletons. On a piece only the relative order of unclamped wall entries needs to be counted. We construct for each such entry a nonincreasing function $f$ on the real line agreeing with its key on that piece as a function of $v$, with

$$
f(v)\in G\mathbb Z,\qquad f(v+2H)=f(v)-2H.
$$

**Outer grid.** For $t\ge U$ the outer operation rounds on the $H$ grid. Below $U$ it agrees with rounding on the $G$ grid. This is the actual spacing down to $U/2$. Below $U/2$ for normal $a$, one has $u>U/2$, so both operands are multiples of $G$ and the positive difference is exactly representable. For subnormal $a$ subtraction here is exact on the $\eta$ grid. At powers of two the grid from below reaches the boundary exactly. Compare [Rump, Ogita and Oishi, §2, equations (2.6) and (2.11)–(2.16)](https://ogilab.w.waseda.jp/ogita/math/doc/2008_RuOgOi_01.pdf#page=6) for monotonicity and the lattice of a rounded sum.

**Inner grid.** For $v\ge2H$ the splits and $v<a<2U$ select a single interval $[2^jH,2^{j+1}H)$ with $1\le j\le p-1$. Its grid spacing $\max(2^{j-p+1}H,\eta)$ divides $H$. Extend both chosen uniform grids to the whole line. Round $v$ to the nearest point of the inner grid, then subtract from $a$ and round to the outer grid, choosing even grid indices at midpoints. Translation by $2H$ is an even number of steps on each grid. It preserves midpoint parity and translates the final value by $-2H$, as required.

**Small differences.** For $0\le v<2H$ use $\max(0,\operatorname{RN}(a-\operatorname{RN}(v)))$ and repeat this interval with a downward shift of $2H$ per period. On the piece the key is positive, so this agrees with it. The outer grid argument applies to positive results and zero belongs to the grid. Values decrease weakly from $a$ and stay at least $a-2H$. For $a<2H$ this follows from the maximum with zero. Otherwise $2H$ and $a-2H$ are representable and monotonicity gives the bound. Thus the function is nonincreasing even at period joins.

**Counting within a piece.** Write $S=2Hz+s$ with integer $z$ and $0\le s<2H$. Replacing $S$ by $s$ in all the extensions adds the same $2Hz$ to every unclamped key. Their mutual order, including ties, is unchanged. Only that order is read from the extensions. Keep the actual clamped order and duration comparisons fixed. This argument does not require $s$ to be an attainable sample.

As $s$ spans the closed interval $[0,2H]$, each extended key $f(s-x)$ drops by $2H$ in steps of at least $G$, hence changes at most four times. The vector has at most $4m+1$ successive values. If any wall is unclamped the endpoint vectors differ by a common translation and give the same order. Thus at most $4m$ orders occur per piece, also sufficient if all walls clamp. Multiplication proves the claim. ∎

## Scope of the checks

* The serial checks covered 3,110 pairs of preparations and supports with 23,325 samples per policy. The two controller profiles matched 164 selected runs, including both tie directions and an earlier binary search construction. Computations with projected keys checked the smaller construction through depth 12, including all 4,096 paths with 315 entries at that depth.
* The integer rounding calculations include 42,398 small-format scalar checks. The binary16 probes examined 209,917 sample visits across seven wall-only preparations, including 11,778 overflowing inner differences. Duration comparisons in B5 rely on the proof.
* The public rounding checks used two related controllers, injected sources and a withheld timer. They covered 26,312 executions and 1,645,872 dispatches, with 220 selected samples at width 51 in the signed construction. With the larger target asked first in each pair, those 220 samples gave 220 different Number orders, of which 219 differed from exact. The large cardinalities in B3 and B4 follow from the arithmetic. These development runs provide no estimate of host frequencies and no independent validation of general driver behavior.
