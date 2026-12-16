# D · How many copies reveal an unknown clock history?

[Article](article.md) · [Supplement guide](README.md) · [Strategy](../reproduction/theory/17A/replay.py) · [Pair test](../reproduction/theory/17B/distinguish.py)

A duration is already due and three wall waits remain unresolved. Suppose we can recreate the same hidden state and choose the next wall reading. For any specified pair of distinct behaviors, one suitably chosen run separates them. How many runs verify a proposed behavior against all alternatives? How many identify the behavior without a proposal?

Each copy permits at most one informative offset. A single offset translates the comparisons for every target together. The need to check particular boundaries under this restriction drives the cost below. This is a decision problem for a repeatable serial preparation. The public controller can make additional observations.

| Active time | Targets | Behaviors | Verify a proposal, worst case | Identify with feedback | Identify with fixed tests |
|---:|---|---:|---:|---:|---:|
| 8 | 1, 2, 3 | 57 | 4 | 5 | 10 |
| 8 | 1, 9, 17 | 57 | 6 | 8 | 24 |
| 19 | 1, 3, 8, 9 | 286 | 7 | 8 | 27 |
| 19 | 1, 4, 8, 9 | 286 | 7 | 9 | 27 |

In the last two rows moving one target by one tick changes the value of feedback while leaving all three other counts fixed. We derive the costs for arbitrary spacings and then show how the first wall read can escape the experimenter's control.

## The preparation and the cost

Use exact integers and serial projection P. At active zero register a duration D and $m\ge1$ wall waits in hidden order. The known positive targets $X=(x_1<\cdots<x_m)$ also identify the wall labels. The hidden duration deadline satisfies $1\le q\le a$ for known $a\ge2$. All wall samples have been zero. Advance to $a$ without service. The previous wall maximum and active coordinate of the last look are both zero. No other work or hidden state is present. No setup transcript is available. The clock remains open and running throughout the experiment.

In a run the experimenter can advance by any nonnegative integer without delivery, query active time and live count, choose wall samples, register fresh waits, cancel individual labels and request one service at a time. All returns, errors and dispatched labels are visible. Cancellation also succeeds on absence. Labels are single use and reuse causes absorbing refusal. Callbacks are inert. No implicit action runs between inputs.

Registering a duration assigns a fresh ticket and a deadline equal to the active coordinate plus the chosen nonnegative delay. Tickets increase strictly and are internal. An explicit look samples the wall and returns the updated maximum. A wall registration samples before inserting its new wait. Service samples exactly when unresolved asks remain. At active coordinate $A$ update the wall maximum to $H$. Process unresolved targets $x\le H$ in target order with ties by ask ticket. Use deadline $A-H+x$ and the ask ticket if this deadline exceeds the previous look coordinate. Otherwise use that coordinate with a fresh ticket. Then record $A$ as the last look coordinate even if nothing moved. An already reached new ask enters at $A$ with a fresh ticket. Service removes the earliest due entry by deadline then ticket, or reports idle.

Behavior means the response to every finite continuation. A **run** starts with one fresh copy of the same hidden cut, counting the first copy. Within a run we allow finite adaptive continuations. A fixed suite chooses its experiments before observing any copies. With feedback each new experiment may use the preceding answers. Require exact answers and minimize worst-case runs. A verifier accepts or rejects one proposed behavior. An identifier must name the behavior without a proposal. The table reports the worst verification cost over proposals and the identification cost with and without feedback between copies. Neither must recover details of an indistinguishable registration history. The distinction between experiments on one machine and on several copies already appears in [Moore, *Automata Studies* (1956), pp. 130–131](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf#page=3).

## One rank per copy

Set $T_j=q$ when wall $j$ was asked before D and $T_j=q-1$ otherwise. The possible $T$ are precisely the integer vectors in $[0,a]^m$ of range at most one. Any subset of walls can precede D. The $a$ layers $\{q-1,q\}^m$ overlap only in one constant vector for each adjacent pair, giving $1+a(2^m-1)$ distinct vectors.

**Theorem D1.** These vectors are exactly the behavior classes. Fix the experimenter's strategy and any transcript from earlier copies. The next run can be simulated using at most one query. Its integer offset $y$ can be chosen before any new information about $T$ is obtained from this copy. The answer is

$$
r_T(y)=\#\{j:T_j\ge a+x_j-y\}.
$$

Conversely, a single run can obtain the answer for any chosen $y$.

**Proof.** At the first look after the cut set $y=H-(A-a)$. A surviving original wall $j$ precedes D after this look exactly when $A-H+x_j\le T_j$. This inequality implies $x_j\le H$ since $T_j\le a\le A$. Projection to zero or below clamps to zero and leaves the wall strictly before $q$. A positive projection equal to $q$ uses the original registration order. These cases prove the comparison including both boundaries. Since successive targets increase by at least one and successive $T_j$ increase by at most one, $x_j-T_j$ is nondecreasing. True comparisons form a prefix. Their number therefore decodes the entire comparison vector.

Before this look, no response reveals the hidden deadline or tickets. D precedes every new duration, including a zero wait at $a$. Its exact deadline is hidden but its due status is known. Wall registration itself first looks. If service can avoid a look because no wall survives, the hidden comparisons have disappeared. Cancelling D also eliminates them. Invalid inputs and refusal reveal only the public protocol. Consequently the first look, if needed, is selected without information about $T$.

Give the simulator the rank over **all** original labels. It can discard cancelled comparisons. The reaching set and the order of moved walls are known, including their order when the clamp assigns fresh tickets. Every original ask predates every newly added duration. Comparisons with D now follow from the decoded prefix, even when the first look is part of service. This determines the ordered due list.

Every surviving entry already due at that look is protected thereafter. A later projection back to $A$ or earlier gets a new ticket at a boundary at least $A$, and equality to the boundary puts it behind the protected entries. All still-future durations are known. Original unresolved targets remain distinct, and any new asks at the same targets are younger. The updated maximum, boundary and all remaining comparisons needed in later transitions are thus determined. Induction simulates the rest of the run, including feedback. Even a low look that admits nothing can exhaust the information available.

For a positive informative $y$, serve at active $a$ with wall $y$ and keep the sources fixed until D runs. The number of preceding walls is $r_T(y)$. More generally for any integer $y$, advance first to $A=\max(a,x_m+a-y)$ and serve at $H=y+A-a$. All walls move on the first look and D is at position $r_T(y)+1$. At $y=a+x_j-k$, the rank is at least $j$ exactly when $T_j\ge k$. Distinct vectors differ on such a comparison and a single run distinguishes them. Equal vectors give the same answer to all runs. This proves both assertions.

## Verification and a fixed suite

For $1\le k\le a$ put $E_k=\{a+x_j-k:1\le j\le m\}$ and let $E_k$ be empty otherwise. Let $c$ count maximal runs of consecutive integers in $X$. For a constant vector of value $t$ put $V_t=E_t\cup E_{t+1}$.

**Theorem D2.** For a mixed vector taking both $k-1$ and $k$, the minimum verifying offsets are exactly $E_k$. For a constant $t$ they are $V_t$. Thus verification costs $m$ for a mixed vector or either extreme constant and $B=m+c$ for an interior constant. A minimum fixed identifying suite needs exactly the offsets in $\bigcup_{k=1}^a E_k$, with size

$$
F=\left|\bigcup_{j=1}^{m}[x_j,x_j+a-1]_{\mathbb Z}\right|
=a+\sum_{j=2}^{m}\min(a,x_j-x_{j-1}).
$$

**Proof.** Think of a cell $(j,k)$ as the question $T_j\ge k$. Cells on a level are incomparable and every lower level precedes every higher one. The possible true sets are exactly the order ideals, since a partially filled highest level requires every lower cell and excludes every higher cell. The maximal true and minimal false cells form the two-sided border. The necessity and sufficiency of the border for individual evaluations are classical [Mannila and Toivonen (1997), §6, Theorem 4, p. 253](https://www.cs.helsinki.fi/u/htoivone/pubs/dmkd97borders.pdf#page=13).

Here a rank answers an entire chain of cells, with each cell in just one such query. Flipping one allowed coordinate between $k-1$ and $k$ alters exactly the answer at $a+x_j-k$. A verifier omitting this offset on its matching path would see exactly the same transcript after the flip. In a mixed vector every flip within the layer is legal. The $m$ tests at that level force both sides of the level, hence by the range bound the whole layer, and determine each coordinate. At a constant, all legal one-step changes give exactly the two boundary levels in $V_t$, and their comparisons force equality. For interior $t$, the two translates overlap once per unit gap, in $m-c$ offsets.

With behaviors as rows and offsets as columns, retaining distinct rows is a pair separation problem [Froese et al., arXiv 1512.01150v2, proof of Theorem 13](https://arxiv.org/pdf/1512.01150v2#page=22). Each informative offset here is the only difference of some pair. Thus all are compulsory in a fixed suite, and together they recover every coordinate. Each successive integer interval contributes its length or the gap from the preceding start, whichever is smaller. This proves the count. Uniqueness concerns sets of offsets. Different continuations can implement the same offset.

## Adaptive cost for any target spacing

For $n\ge1$ split $X$ at gaps **strictly larger** than $n$. Let $s(n)$ be the largest last-minus-first span of a resulting block, zero for a singleton. Define

$$
N_{-1}=2,\qquad N_k=2N_{k-1}+s(N_{k-1})\quad(k\ge0).
$$

**Theorem D3.** The exact minimum worst-case cost of identification with feedback is

$$
D^*=m+c+\min\{k\ge0:N_k\ge a+1\}.
$$

A strategy is a multiway decision tree with unit test costs and one class per behavior, as in [Cicalese, Laber and Saettler, ICML 2014, §§1–2](https://proceedings.mlr.press/v32/cicalese14.pdf#page=3). Among constants a query cuts the candidates at thresholds $p_j=a+x_j-y$. Parallel ordered search can place probes freely [Snir, §2, Theorems 2.1–2.2](https://snir.cs.illinois.edu/listed/J13.pdf#page=3). The clock must translate all thresholds together. Two steps give the optimum under this restriction.

### Step 1 · Why a tree on constants suffices

Restrict a full strategy to the constants $0,\ldots,a$ and contract queries that fail to split the remaining interval. For a splitting tree let $P_t$ be the offsets on the path to $t$. No offset can split twice on one path. By Theorem D2 the original path must also contain every offset of $V_t$. Thus a lower bound is

$$
\min_{\text{splitting trees}}\max_{0\le t\le a}|P_t\cup V_t|.
$$

For the converse follow a splitting tree while multiple constants remain. Each answer gives lower bounds $T_j\ge p_j$ on the decoded prefix and upper bounds $T_j\le p_j-1$ elsewhere. Let $L$ be the largest lower bound and $U$ the smallest upper bound over all coordinates and all answers, including 0 and $a$ respectively. The consistent constants are precisely $[L,U]_{\mathbb Z}$.

* If $L=U=t$, some coordinate is at least $t$ and some at most $t$. The range bound puts every coordinate between $t-1$ and $t+1$. Ask the missing offsets in $V_t$ to resolve them all. This also handles a mixed vector that has followed a constant to its leaf.
* If a response first eliminates every constant, $L>U$. Since the maximum is at least $L$ and the minimum at most $U$, necessarily $L=U+1$. The vector is mixed in this layer. Ask the missing offsets in $E_L$. Immediately before this answer the interval of consistent constants contained $U$ or $L$, since its lower end was at most $L$ and its upper end at least $U$. Pick such a constant $t$. Every query so far, including the one producing the conflict, lies on its tree path. Also $E_L\subseteq V_t$. The total cost is at most $|P_t\cup V_t|$.

This proves the lower bound exact even for responses absent from all constant branches at a node.

### Step 2 · How long an interval fits the budget?

On a path to $t$ call a query a hit if it is in $V_t$, otherwise a miss. For an interior $t$, a hit means that some $p_j$ equals $t$ or $t+1$. Its total completed cost is $B$ plus the misses on its splitting path.

Consider any integer interval with at least three values. Its left endpoint has at most one more miss than its neighbor. They share a path through the split separating them. That split hits both and leaves the endpoint alone. Before separation, the only threshold hitting the neighbor alone lies one step above that neighbor. Once such a query occurs the common child ends at the neighbor. All later splits while they remain together can only separate them. The right endpoint satisfies the reflected argument. This reasoning also holds at global endpoints, where only levels $1,\ldots,a$ count. Intervals of length one or two incur zero misses. The global endpoints require $m$ hits, at least one fewer than $B$, so neither increases the maximum over interior constants.

Now work on any translated integer interval, allowing hits at $t$ or $t+1$ anywhere on the line. For interior constants this convention agrees with the test above. Define capacity for budget $k$ as the greatest interval length permitting at most $k$ misses on **each interior value**, with the two endpoints unconstrained. At $k=-1$ a feasible interval has no interior, so capacity is two. Shorter subintervals inherit feasibility by pruning. Translation is allowed by changing $y$.

At any split, every interior value of a child misses that query. Every child endpoint interior to the parent is hit. Thus each child must have length at most $n=N_{k-1}$. This also suffices. Choose a tree with interior budget $k-1$ in each child. Its endpoints incur at most $k$ misses by the neighbor argument, or none for lengths at most two. Including the parent split leaves at most $k$ misses for every parent interior.

The thresholds actually splitting $[l,u]$ are the ones in $(l,u]$. They form a translated contiguous block of $X$. Each internal gap equals one child length and hence is at most $n$. Their sum is at most $s(n)$. The two outside children contribute at most $2n$ more values. Conversely choose a block attaining $s(n)$ and translate its first cut to $l+n$. Place $n$ values in the last child starting at the final cut. Neighboring targets outside the block are more than $n$ away and supply no other splitting cut. The interior gaps all fit. This attains $2n+s(n)$, proving the recurrence and Theorem D3.

For a requested length above two use the first capacity that reaches it and trim on the right. The length exceeds the preceding capacity $n$, so the first cut survives. For length two split between the values. The [constructive procedure](../reproduction/theory/17A/replay.py) computes the optimum in $O(m\log(a+1))$ integer operations by scanning the gaps once per capacity, which at least doubles. This bound concerns computing the value. It gives neither constant bit cost nor the size of an expanded tree. At $a=19$ the two layouts in the opening table have capacities $2,6,20$ and $2,5,18,44$. Both require seven hits for an interior constant. Their worst paths need one and two further queries respectively.

### Widely separated targets

When successive gaps are at least $a$, each informative query tests just one valid cell. Then

$$
D^*=\lceil\log_2(a+1)\rceil+2(m-1).
$$

Binary search on one coordinate followed by at most two comparisons on each remaining coordinate attains this, since the others differ by at most one from the first. Conversely a pruned splitting tree on constants is binary. A deepest pair of sibling leaves includes an interior constant because $a\ge2$. Its depth is at least $\lceil\log_2(a+1)\rceil$. At most two retained splits hit that constant, one on each adjacent boundary. The original path needs all $2m$ hits. Restoring the missing ones proves the bound. For fixed $m$ and $a=2^b$, the fixed cost is $m2^b$ and the adaptive cost is $b+2m-1$.

## Changing the observation

**One copy.** Because $F\ge a\ge2$, no one offset can identify every vector. Before that query the run has no information about the hidden comparisons. Verification on one copy is possible exactly for a single wall and an extreme constant.

**Only the first dispatch.** Allow the original actions and observations up to the first dispatch. Its label is the **final observation from that copy**. Individual cancellation lets us isolate any wall $j$ against D and serve at active $a$ with sample $a+x_j-k$ to test $T_j\ge k$. Conversely, before that dispatch no earlier response reveals the hidden comparisons. While D survives, only the smallest surviving original target reached at the first look can beat it to first place. Later promotions fall behind D, new waits cannot precede D and cancelling D erases the disputed comparisons. Thus a copy tests at most one cell.

Each of the $am$ cells is compulsory for fixed identification by the single-coordinate flips in Theorem D2. With feedback, the binary search and lower bound for widely separated targets now apply at every spacing, giving $\lceil\log_2(a+1)\rceil+2(m-1)$ runs. Verifying an interior constant takes $2m$ cell tests. Without cancellation only the first target can supply a comparison, making some pairs inseparable for $m>1$.

**Counts without names.** Now permit further service, individual cancellation and count queries. Even if *every* dispatch name is hidden, make all walls move as in Theorem D1. After service $j=1,\ldots,m$, try to cancel wall $j$ and read the count. Until the first extra removal it equals $m+1-j$. At $j=r_T(y)+1$ the service has removed D instead of wall $j$, so the count drops below that prediction. Stop there, or infer rank $m$ if this never occurs. Thus each rank is available and the costs of Theorems D2 and D3 apply. If dispatch names are hidden and cancellation is disabled, the order of already due labels is invisible. Counts, later eligibility and the set of consumed labels are unchanged by their permutation.

**Two walls distinguish the experiments.** Let A and B have targets 1 and 2. At active zero prepare the three constant vectors in the table by registering D with delay one before both walls, delay one after both, or delay two after both, respectively. Each wall ask samples zero. Advance to $a=2$ and serve with wall 2. If A runs first, serve once more without observing the second name, cancel B and read the count.

| $T$ | Due order at the first service | First label | Later count if A was first |
|---|---|---|---|
| $(0,0)$ | D A B | D | No further test |
| $(1,1)$ | A D B | A | 0 |
| $(2,2)$ | A B D | A | 1 |

In the middle row B is still live when cancelled. In the last it has already run, leaving D. Continued observation thus separates three cases in one run even if only the first dispatch is named.

Over all seven behaviors, stopping at the first dispatch costs **four copies** for identification, with or without feedback. On the path for $(1,1)$ every one of the four single-cell flips must be ruled out, and testing all four cells suffices. With continued counts and cancellation the cost is **three copies** in both settings. Any identifier must in particular verify $(1,1)$ on its matching path. This requires the three offsets $V_1=\{1,2,3\}$, which also suffice to identify every behavior by Theorem D2. The reconstruction checks all 12 preparations and minimizes over the two query families. The reductions above justify considering just those queries.

**A restricted pair test.** Hold service to $a$, choose a single reading $y$ in a specified nonempty finite union of closed nonnegative integer intervals and keep both sources fixed through delivery. Make no additional interventions. For vectors $T,T'$ define $\theta_j=a+x_j-T_j$ and $\theta'_j$ analogously. Their $j$th answers differ exactly on the integer interval

$$
[\min(\theta_j,\theta'_j),\max(\theta_j,\theta'_j)-1]_{\mathbb Z},
$$

empty for equal thresholds. For rank, take the union over all columns and intersect with the allowed readings. The true positions always form a prefix, so differing comparison vectors cannot have the same rank at that reading. For the first label take only the first column. For waiting counts taken before and after **each due delivery**, the separating set is empty since the number due is one plus the number of reached targets. Stopping upon recognition of D would use extra information. The [pair test](../reproduction/theory/17B/distinguish.py) reports both separating and agreeing intervals. A malformed or unsupported declaration is unresolved.

**Wall 13.** Take $a=8$, $X=(1,9,17)$ and $q=4$. Move the ask for target 9 across D. Only at $y=13$ does its projection $8-13+9=4$ expose the old ticket.

| Registration | Due order at 13 | Counts |
|---|---|---|
| 1, 9, D, 17 | 1, 9, D | 4, 3, 2, 1 |
| 1, D, 9, 17 | 1, D, 9 | 4, 3, 2, 1 |

Removing 13 from the support loses the distinction entirely. Keeping 13 but observing the first label loses it too.

## When cancellation chooses the question

On the pinned deadline and exact controllers, register A for wall 2, B for wall 4 and D for duration 2 in the orders below. Both sources begin at zero. At active 3, before delivery, all four histories have a visible request for a two-millisecond timer. Cancel A with wall still zero. Raise wall to 5 without advancing active time and deliver the remaining work on separate turns. As a control raise wall before cancellation. The observer needs only the order of B and D.

| Order of asks | $(T_A,T_B)$ | Wall samples from cancellation at 0 through delivery | Dispatch | Wall samples from cancellation at 5 through delivery | Dispatch |
|---|---|---|---|---|---|
| DAB | (1, 1) | 5 | DB | 5 | DB |
| BDA | (1, 2) | 5 | BD | 5 | BD |
| ADB | (2, 1) | 0, 5 | DB | 5 | DB |
| ABD | (2, 2) | 0, 5 | DB | 5 | BD |

A and D requested equal delays. In these preparations the earlier ask determines which queue the timer covers. If A came first, its cancellation replaces the timer and samples the wall while arranging a turn for the overdue D. If D came first, the timer remains and the first sample waits for delivery. At a first sample of 5, B projects to $3-5+4=2$ and wins exactly when asked before D. A first sample of 0 at active 3 instead moves the boundary to 3 and puts B behind D. The controller traces show BD after cancellation at zero exactly when $T_A=1$ **and** $T_B=2$.

No fixed rank with any decoder gives this partition. Its terms test $T_A\ge5-y$ and $T_B\ge7-y$. On these four rows only $y=3$ varies with A and only $y=5$ with B. At 3 the first two rows agree in rank and differ in dispatch. At 5 the second and fourth do so. All other offsets have constant rank. The control is decodable at 5. The fixed public calls let hidden tickets select the first sample, violating the serial premise. This leaves the optimum for unrestricted public clients open.

Other public calls remove information. Without A, a first reading of 5 still separates the two ask orders and 4 does not. A completed automatic advance to 3 has already run D at 2, so the intended intervention is too late. With service withheld and B asked first, reading active time at 3 preserves the distinction. Reading the wall at zero there protects D and eliminates it. The 36 boundary executions are exposed examples.

## Evidence and limits

The finite solver enumerated raw setups and optimized by explicit separation and decision trees. The cross-check matched 282 instances, 48,024 setups and 8,714 classes counted within instances. Three bounded transition graphs tested arbitrary continuations to stability. The interval comparison checked 48,000 combinations against literal dispatch.

The public worker recreated each hidden preparation on a fresh controller with ordinary injected sources. The first timer was retained until active $a$ and wall $y$. Each later turn served one due label at fixed readings. At wall 13 each profile made six post-setup reads per run. Only the rank reached the identification algorithm. The harness knew the setup and checked the result. The worker accepts at most 100 targets and nonnegative integer coordinates through 1,000,000. The reported examples use much smaller inputs, with both profiles exact on the relevant operations. There is no cloning assumption about the public API.

| Targets at active 8 | Setups per profile | Fixed runs per profile | Adaptive runs per profile | Largest adaptive cost observed |
|---|---:|---:|---:|---:|
| 1, 2, 3 | 192 | 1,920 | 880 | 5 |
| 1, 9, 17 | 192 | 4,608 | 1,452 | 8 |

The two layouts plus the two wall-13 histories at all 26 readings from 0 through 25 gave 17,824 matching fresh controller instances across both profiles. This supports the specified construction. The proof of optimality depends on the serial model, identical preparations, the available interventions and the declared observer.

Finally an implementation outside the assumed family can follow a valid path. For $a=5$ and $X=(1,2)$ an always-one responder imitates $(5,4)$ on the strategy's questions 1 and 2, yet fails at 0. The control exposes the same responder with $X=(1,3)$. Identifying behavior under a family promise cannot establish that promise.

The internal mathematical review tested the optimization separately from the reduction to ranks. Two computations minimized worst-case depth over full candidate subsets. The first covered the four opening examples and 869 more layouts. The second repeated the four examples and 185 of the others, then added 32 five-wall layouts. The optimum agreed with D3 on every one of the 905 distinct layouts. Both computations assume D1. The [prior-work comparison](literature.md) compares machine copies, binary probes and charged groups of probes. The distinction depends on which answers one probe can return. No priority claim follows from these checks.
