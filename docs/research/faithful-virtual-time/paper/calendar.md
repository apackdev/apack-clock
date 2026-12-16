# From a wall reading to a program verdict

*Technical note to [What a Virtual Clock Must Preserve](article.md)*

A wall reading can change the order of two callbacks even if the program discards the value. Can the change make a retry possible? The answer depends on whether an expiration can still prevent the retry when the program regains control. To decide this we need the order of service, the cuts at which the program can intervene and, for replay, the time by which a simulator must choose a continuation.

This note gives procedures for those decisions. A positive witness specifies a schedule. An exclusion can be checked by following local transitions, even when listing all schedules would take exponential space.

## The experiment

Fix one external scenario, including the responses to actions the client might take, and a successful cut in an exact integer clock history. Account separately for earlier errors and refusals. Keep the client's memory, the monitor of earlier events, remaining budgets and any prior commitments. Resolve questions about earlier deliveries from that record. Even equivalent clock histories can lead to different decisions if the client remembers different things. One may merge histories with the same future responses under the same policy when all this other state agrees too. Induction on successive actions gives the same replies and client transitions. Correlated external choices must retain their joint possibilities.

### What reaches the queue

Active time $a$ starts at zero and advances by nonnegative increments. A wall look takes an integer sample, updates the largest sample $S$ seen so far and returns $S$. Let $C$ be the active coordinate of the preceding look. Labels are distinct. Each registration gets a new ticket larger than all earlier tickets. Order admitted jobs by active deadline and then ticket, smallest first. A relative delay $u\ge 0$ gives deadline $a+u$. A wall request at target $x$ first looks and, if $x\le S$, enters at $a$. Otherwise keep it unresolved, ordered by target and then ticket.

Under **projection**, at each look process the newly reached targets in that order. With the updated $S$ and the old $C$, compute

$$
p=a-(S-x).
$$

For $p>C$ admit the job at $p$ with its original ticket. Otherwise admit it at $C$ with a fresh ticket. Then set $C=a$. An unresolved request always has a preceding look. Under **placement at service**, collect newly reached targets in a separate committed list and place them at the active coordinate of the next service, issuing new tickets in list order. For this policy we require both unresolved and committed lists empty at the cut. To see the difficulty, let a wall target be reached at active 1, with an admitted delay due at 2. Both jobs stay live through 2 unless served. Service at 1 would give the wall job first. Waiting until 2 places it behind the older delay ticket. No fixed priority list with persistent eligibility has both behaviors.

### What the program can do

Prescribe a tape of $T\ge1$ epochs, numbered from 1. Each starts by advancing active time and looking at the wall, **even with no service opportunities**. Both inputs then remain fixed until the next epoch. The entire tape is independent of scheduling and client actions.

* Offer an ordered list of slots in each epoch. Independently skip each slot or attempt service once. A service looks again if unresolved targets remain and removes the first admitted job due by now, if any. Idle attempts are invisible. Callbacks record only their own label. No new jobs enter.
* After all slots of an epoch the client may ask whether a label has ever run and may withdraw jobs. Answers can determine later questions, their times and withdrawals. Use an explicit finite deterministic tree with actions in nondecreasing epoch order. Leaves give verdicts. Service and obligations continue to $T$ even after a verdict.
* A job's last opportunity includes service at its cutoff. Fixed cutoffs and withdrawals both act after service. Truncate at $T$ when deciding deliveries within the experiment. Retain actual cancellation times separately if counting jobs still waiting. Withdrawing a delivered or already withdrawn job has no further effect.

Together the tape, slots, fixed cutoffs and service rule specify the calendar. Write $r_i$ for the first epoch of eligibility **on this tape**, ignoring deletion, and $c_i$ for the inclusive cutoff after withdrawals on a given path. A job already due at handoff has $r_i=1$. Allow unrestricted skipping or impose one of two promises with integer delay $L\ge 0$ in epochs. Only jobs with $r_i+L\le c_i$ impose a requirement.

| Promise | Required in $[r_i,r_i+L]$ |
|---|---|
| Individual deadline | Delivery of $i$ |
| First response | At least one actual delivery of any label |

One delivery can answer several windows. There is no renewal. A withdrawal at the deadline leaves the requirement in force. If a later cancellation of an already served job removes a future requirement, its own delivery already satisfied it.

**What if the promise predates the tape?** Suppose one job became eligible at epoch 0 and remains unserved. Take $L=1$, cutoff 2 and a single slot at 2. A new promise starting at 1 permits delivery at 2. An outstanding promise from 0 requires service by 1, so the calendar is infeasible under either rule. An earlier delivery of a different job at 0 would already have answered a first-response promise, leaving an individual deadline outstanding.

At handoff, check which prior promises were satisfied or violated. Keep each remaining obligation separately with its original deadline and withdrawal rule. Compiling the queue cannot recover that information.

### Example with two service epochs

At active and wall zero, look, request expiration W at wall 1 and register retry R after one active unit. Withhold service. At active 1, wall 0, request a reading and discard it. Compare a genuine look with a hypothetical wrapper returning the stored zero. Both service epochs then have active 2 and wall 3. After the first, cancel R if W ran. After the second, report whether R ran. Both fixed cutoffs are 2. If W runs in epoch 1, cancellation at the end of that epoch shortens R’s effective cutoff to 1. Skipping is unrestricted. The wall has already expired before any possible retry.

Projection gives $p=0$ for W. The stored answer leaves $C=0$, so W precedes R. The genuine look sets $C=1$, so W ties R and loses on its new ticket.

| Reading | Slot epochs | Possible outcomes |
|---|---|---|
| Stored zero | 1, 2 | No retry |
| Genuine look | 1, 2 | No retry or retry |
| Genuine look | 1, 1 | No retry or retry |

In the first row a first delivery of W either triggers cancellation or uses the last slot. In the second, R can run even if service waits until the last slot. In the third, the decision is irrevocable by the end of epoch 1. The four-arm check also places both slots early with the stored answer. W and R can then both run before cancellation. The wrapper is hypothetical. The [certificate input](../reproduction/theory/45/retry.py) represents the preparation by an extra slotless epoch, at $(1,0)$ for a look or $(0,0)$ for the stored answer. In the latter case visiting active 1 without looking or serving changes nothing at the next service cut. This indexing adds one to both split epochs below.

## From the tape to all attainable verdicts

**Compilation theorem.** For a fixed tape and the service promises starting on it, a single priority list with nondecreasing releases represents every schedule under the stated restrictions. For unrestricted skipping and individual deadlines, a reverse scan per leaf occurrence decides exactly which verdicts occur and constructs a schedule for each. A graph below handles first response as well. These claims assume that no further inherited constraint restricts the schedules.

### Compile once

Run the tape without service or deletions, ignoring even fixed cutoffs. At the first epoch take the **whole** due list after the look. Newly reached jobs can precede jobs already due at handoff. The old jobs keep their relative order. For example, register a wall target of 1 and a delay of 1 at both zeros. Advance to active 2 without a look. The delay is due, but a first look at wall 4 clamps the target to active 0, placing it first. At each later epoch append the new suffix of the due list. Assign each listed job release equal to the epoch when it first appears. Put never-due jobs at the end with release $T+1$.

To prove that a suffix suffices, every job due at the preceding look has deadline at most the old $C$. An active deadline becoming due later exceeds $C$. Any newly reached target enters above $C$ or at $C$ behind all old ties. The old list thus remains a prefix, even at zero advance. For placement at service only active deadlines remain under our restriction.

Now restore service and deletions. The mandatory looks preserve the same maxima and boundaries. Extra looks in an epoch reach no further targets. Deletions can change ticket numbers but preserve the order of surviving tickets, the precedence of old over newly issued tickets and the order within each new group. Induction leaves precisely the surviving subsequence at each cut. Hence each attempted service takes exactly the first live released job, in both directions of the correspondence.

Within an epoch $k$ deliveries take the first $k$ eligible survivors. Attempting the earliest $k$ slots and skipping the rest realizes the same deliveries and answers. Thus a word of delivery **counts**, one per epoch, determines the client history on a fixed calendar. Different attempt masks can yield that word. Different count words can also yield the same final list of labels. A callback that registers work or a client acting between slots would require another argument.

### Solve a path backwards

Freeze a path's withdrawals. Start with each allowed interval $[r_i,c_i]$, possibly empty. Each positive answer requires delivery and tightens its upper endpoint to at most the inspection epoch. Each negative answer forbids delivery through that epoch. Individual deadlines add the corresponding positive requirements. Keep release and retirement separate from these constraints. A job forbidden to run can still block every later job.

Process jobs in reverse priority, keeping the earliest selected slot of the suffix, initially absent. Select a slot for $i$ if delivery is required or if that suffix slot exists and its epoch is at most $c_i$. Choose the latest allowed slot strictly before the suffix slot, using the entire calendar when the suffix is empty. Compare slot positions even at equal epochs. Reject if no such slot exists. Otherwise, when neither condition requires selection, omit $i$.

Every selected job must occur in every realization, no later than its assigned slot. Indeed, suppose this holds for the suffix. If its first selected job meets an unretired $i$, it also meets an unretired $i$ at any earlier possible service. Release order ensures $i$ has been released. So $i$ must run first. A required $i$ must likewise precede any selected successor. Taking the latest allowed earlier slot preserves the induction and makes failure conclusive.

Conversely, in the constructed schedule every omitted predecessor has retired by the next selected slot, strictly before its epoch. Serving exactly the selected slots realizes the prescribed answers. Induction through the client then justifies the frozen withdrawals. This proves feasibility and componentwise latest service, counting absence as infinity. Trying all leaf occurrences completes the proof.

With $n$ jobs, $s$ sorted slots, $B$ leaf occurrences and depth $h$, binary search and a mutable path stack cost $O(s+B(h+1+n\log(s+2)))$ comparisons and index operations after compilation. A succinct program can have an exponentially larger explicit tree. See the [compiler](../reproduction/theory/34/handoff.py), [scan](../reproduction/theory/34/timed.py) and proofs.

### What a pass establishes

Report infeasibility if no complete execution survives. For a menu of allowed internal calendars take the union within each scenario, reporting infeasible alternatives. Check every promised external choice separately. Write $H,V$ for the nonempty reference and virtual verdict sets. For an acceptable set $G$, reference safety means $H\subseteq G$. The implication

$$
V\subseteq G\quad\Longrightarrow\quad H\subseteq G
$$

holds for every $G$ exactly when $H\subseteq V$. Take $G=V$ for necessity. Reverse inclusion instead makes each virtual verdict a possible reference verdict. For a fixed requirement, direct reference safety can hold without coverage. A single passing run needs a separate reason to generalize, such as a unique attainable verdict. An infeasible virtual experiment prevents the comparison while leaving a reference-only decision available. Unsupported inputs and resource exhaustion leave the requested result undetermined.

## When two observations suffice

Fix one feasible path on one calendar under unrestricted skipping or individual deadlines. Observe $m$ further bits asking whether particular labels ran by particular epochs. These questions introduce no actions. **The complete singleton and pair projections determine the entire report family.** Project after service. Removing unobserved jobs before service can remove blockers.

### Proof by order encoding

Following the [order encoding of Petke and Jeavons, §5](https://www.cs.ox.ac.uk/files/4014/maxclosed_orderencoding_v16_TR.pdf#page=8), let $x_{ih}$ indicate delivery of $i$ by slot $h$, starting false at slot zero and nondecreasing in $h$. At a forbidden slot impose $x_{ih}\Rightarrow x_{i,h-1}$. For each $i<j$ and each slot $h$ through the **actual** cutoff $c_i$ impose

$$
x_{jh}\ \Longrightarrow\ x_{i,h-1}.
$$

Indeed, at the delivery of $j$ the predecessor $i$ was released and could not have retired. Conversely, serve at each first true bit. The implications prevent collisions and ensure each earlier job has run or retired. An inspection or deadline fixes the bit at the last slot through its epoch, using slot zero if necessary.

These constraints survive bitwise intersection and union, as does their projection. This is the implication representation of [Creignou, Kolaitis and Zanuttini, Table 2 and Proposition 3](https://users.soe.ucsc.edu/~kolaitis/bio11/papers11/jcss08-creignou.pdf#page=10). Explicitly, let $E$ be the least set of positive answers, obtained by the latest schedule. For each question $j$ repeat the scan requiring a positive answer there. Record the least such set $E_j$ or its impossibility. A report $X$ is possible exactly when

$$
E\subseteq X,\qquad j\in X\ \Longrightarrow\ E_j\text{ exists and }E_j\subseteq X .
$$

Necessity follows by minimality. For sufficiency take the union of $E$ and those $E_j$. Each violation involves at most two bits. Thus $m+1$ scans suffice, with infeasibility recorded separately.

Consequently inclusion into such a family can be checked on these projections. For terminal label sets a common priority order also determines the word. Singletons alone fail. Give A and B priority in that order with eligibility intervals $[1,1],[1,2]$. Slots at 1 and 2 admit B alone. Two slots at 1 do not, although either label individually can be present or absent. See the queue proof and attribution. Unions over calendar alternatives or hidden paths with one or several inspections need not preserve the implication representation.

### Why first response can require almost all labels

Fix a common horizon, compiled priority order, release epochs, inclusive cutoffs and first-response delay. Compare two feasible calendars differing only in their slots. With $n\ge3$ jobs, any missing reference set can be excluded by observing at most $n-1$ terminal labels. The bound is sharp when the horizon and delay may grow.

An exclusion on a set of labels means that no target schedule agrees there with the missing report. One may need to observe absences as well as deliveries. We compare final sets for a single fixed calendar on each side, without further conditioning on an inspection path.

First, union closure survives. Take coordinatewise earlier deliveries from two schedules, using infinity for absence. The optional constraints above still hold. In each required window choose the largest index delivered there in either schedule. Its earlier delivery cannot precede the window, since that schedule would then need a still larger index inside it. Thus the union answers every window.

**When can every label be necessary?** Take the virtual calendar alone, with family $V$ of terminal sets. Let $S$ be a missing set. Exclusion requires all $n$ labels **exactly when** $S$ is empty and $V$ consists of all nonempty subsets.

Indeed, needing every label means every single-bit change of $S$ occurs. A witness agreeing off that bit must change it. Conversely these changes conceal the difference on every proper subset of labels. If no window binds, the optional pair test already gives a smaller exclusion. If a window binds, the empty set cannot occur. Thus a missing singleton lacks its deletion neighbor. If $S$ has at least two members, the union of two different single deletions would restore it. Only the empty set remains. Its neighbors are all the singletons, which generate every nonempty set by union. This proves both directions.

Under common compiled data a window binds on both sides or neither. The exception is impossible, proving the upper bound. In fact, for this direction of comparison it suffices that some reference window binds whenever a virtual one does.

**Recognizing the exception from the input.** The target admits precisely the nonempty subsets exactly when **only label $n$ imposes a window** and it offers slots at epochs

$$
r_n\le t_1,\qquad t_i\le c_i<t_{i+1}\ \ (1\le i<n),\qquad t_n\le r_n+L.
$$

Some window must bind to exclude the empty set. If an earlier label $i$ imposed one, a singleton delivery of $n$ would have to occur by $r_i+L\le c_i$, while $i$ still blocked it. Thus only the last window can bind. Each singleton must run inside that window after every predecessor has retired, giving the chain. Conversely, for any nonempty subset attempt just its indexed slots. Every requested label is live then, all predecessors have retired, and the sole window receives service.

This needs $n$ distinct epochs, so $L\ge n-1$. The chain alone is insufficient. With releases $(1,1,2)$, cutoffs $(2,3,4)$, slots $(2,3,4)$ and $L=2$, label 2 also requires a response by 3. Label 3 cannot run alone. See the direct proof and [boundary checks](../reproduction/theory/49/boundaries.txt).

For sharpness take, in order,

$$
A_i=[1,i]\ (1\le i\le n-2),\qquad B=[1,n+1],\qquad C=[n,2n-1].
$$

With $L=n-1$ only $[1,n]$ and $[n,2n-1]$ require responses. Give $V$ slots $1,\ldots,n-1,n+1,n+2$. Move the slot at $n+1$ to $n$ on $H$.

Both calendars admit every word in priority order of length at least two containing B or C. Serve each desired $A_i$ at $i$. If any A ran, use the movable slot for B if desired and $n+2$ for C if desired. Otherwise serve B at $n-1$ and C at $n+2$. The second window forces B or C. A singleton must answer both at $n$, possible only on $H$ and only for B, which precedes C. Thus the sole extra word is B. Hiding any other label permits adding it to B without changing the view. All $n-1$ other absences are necessary. See the one-slot construction and fixed-delay lower bound and interval algorithm.

### Why identical registrations do not suffice

Register $n-1$ delays of one followed by a delay of two at active zero. Give label $i$ cutoff $i$, set $T=n$ and $L=n-1$, and offer one slot each epoch. Hold the wall fixed. On the reference tape active time is one at the first epoch and two thereafter. On the virtual tape it is two throughout.

The last label becomes eligible at 2 on the reference and at 1 virtually. Its response deadline is beyond the horizon in the first case and exactly at the horizon in the second. No other window binds. Without promises every subset is possible by attempting just its indexed slots. At each such slot the chosen label is due and every earlier label has retired. Thus the reference allows every subset, while the virtual side allows exactly the nonempty ones. A missing empty report now requires **all** $n$ labels. Only the first active sample changed.

This example attains equality in the delay bound. It concerns the full family of final sets. Projecting a union over hidden calendars or conditioning on further client actions changes the question. See the small-calendar enumeration.

## Computing how long a choice can wait

For a known experiment and two attainable distinct verdicts $a,b$, define $d(a,b)$ as the **latest first unequal epoch** of two legal count words ending in those verdicts. We can compute it without enumerating the words.

### One graph per leaf occurrence

Freeze a path as before, including any first-response windows. After each epoch retain $(p,e)$, the last delivered priority index and its epoch, initially $(0,0)$ with jobs numbered from 1. The zero epoch is a sentinel for no delivery on this tape. It records no prior satisfaction. Earlier jobs have run or retired and all later jobs are undelivered. For epoch $t$ offer every prefix of the live released suffix after $p$ up to slot capacity, stopping before the first prohibited delivery. Zero keeps the state. A positive count updates it to the last selected index and $t$.

Test two conditions at the end of service.

* Every required delivery of $i$ due at $t$ needs $p\ge i$. Use the earlier of cutoff and positive inspection time and include individual deadlines when binding. Since $c_i\ge t$ for each test, a later index could never have passed an undelivered $i$ by this time.
* Every first-response window ending at $t$ requires $e\ge r_i$. This tests for an actual delivery inside it.

The conditions enforce every timed answer and promise. Hence induction through the client validates the withdrawals, and each actual run follows the graph of its leaf. Mark terminal states viable and prune backwards to retain exactly the transitions with legal completions.

For reuse, a still-binding earlier obligation that reduces on a fixed path to a required delivery by a specified epoch or to some delivery in a residual interval $[1,d]$ can be imposed as an extra test of the corresponding form. Test the individual requirement no later than retirement and the response requirement at $d$ using $e\ge1$. This presupposes a deadline within the tape and prior satisfaction already resolved. General commitments depending on earlier history can require additional state.

For each viable pair of leaves with verdicts $a,b$ **on this same calendar**, follow shared counts in their pruned graphs. A common extendible prefix forces identical deliveries and actions by determinism. One state coordinate $(p,e)$ therefore suffices for both. Prefixes reaching it can merge because each fixed leaf graph already enforces every past constraint and specifies all future ones. The last nonempty common layer $\ell$ is strictly below $T$. Recover a prefix using predecessors and extend separately. The first difference is $\ell+1$. Maximize over leaf pairs, separately on $H$ and $V$.

There are at most $N=1+n\min(s,T)$ states per layer per leaf. With maximum required indices and window starts tabulated per epoch, each state takes $O(n+1)$ work. After compilation a requested split and attainable verdicts cost

$$
O\big(B(h+n+s+T)+B^2TN(n+1)\big)
$$

indexed operations with direct tables. The implementation analysis accounts separately for sorting and copying path tuples.

### Binary matching

On a common horizon, before choosing the virtual count at $t$, see reference counts through $\min(T,t+\delta)$. Both calendars are known, choices irrevocable and past disclosures retained. Require a legal response to every legal input matching only the terminal verdict. Check feasibility and coverage first. A missing verdict defeats even complete preview. A covered singleton takes one fixed response.

For exactly two reference verdicts $a,b$, possibly among more virtual ones, the minimum preview is

$$
\delta_*=\max\{0,d_H(a,b)-d_V(a,b)\}.
$$

Indeed, if $d_V+\delta<d_H$, an attaining reference pair looks identical through the decision at $d_V$. A common virtual prefix through that epoch cannot support both answers. Conversely play the common prefix of an attaining virtual pair. At $d_V$ the reference disclosure reaches $d_H$ and determines the answer. Finish with the corresponding continuation.

The genuine split retry has $d_H=2$ because skipping first preserves both answers. Both early slots give $d_V=1$. One epoch of preview suffices even though no active time passes between epochs. The binary rule is a finite instance of established comparisons of colored words. With more verdicts each pair still gives a necessary bound. See [Which choices must remain possible together?](choices.md) for the obstruction, the general game for arbitrary verdicts and the fixed-batch procedure for matching delivered words.

## Checking attainment and exclusion

A pair of executions proves a split **at least** as late as claimed. To certify equality the reader must exclude every later split. The following certificates use unpruned transitions reconstructed from the input.

For every reachable leaf occurrence supply one complete count word. For each leaf claimed unreachable include its initial state in a set of dead rows $(i,t,p,e)$, where $i$ identifies the leaf and $t$ counts completed epochs. Require $t<T$ and include every locally allowed successor in the set. A completion would force a terminal row, a contradiction. Conversely all states without completions form such a set. Include dead states of otherwise reachable leaves when needed. This checks infeasibility, safety and coverage without trusting an asserted verdict list.

For a split $d$, supply two legal words of the respective verdicts first differing at $d$. If no later opportunities exist this suffices. Otherwise include a joint root row for every reachable leaf pair of the two verdicts. A joint row $(i,j,t,p,e)$ must have $t<d$. For every shared next count in the two unpruned graphs require either a checked dead successor on at least one side or equal successor coordinates with the next joint row included.

Two completions agreeing through $d$ could never take the dead alternative, forcing a forbidden row at $d$. Conversely collect the states of all common prefixes admitting separate completions. A shared next count either kills a completion or extends such a prefix, so these rows suffice. Applying the binary rule to both checked splits proves the preview claim.

The [writer](../reproduction/theory/44D/emit.py) needs at most $BTN$ dead rows, $B^2TN$ joint rows and $B+2$ words per side. The [reader](../reproduction/theory/44D/inspect_cut.py) allows redundant rows, for which $1+nT$ replaces $N$. Checking all next counts remains polynomial. See the certificate specification and [input limits](../reproduction/theory/39/language.py). The executable reader starts job indices at zero and uses $(-1,0)$ as its sentinel. Its command interface allows at most 8 epochs, 14 slots per side, 12 jobs and 255 client nodes. The proof concerns growing explicit inputs. A byte limit, an unsupported request or a covered replay question with more than two reference verdicts earns no conclusion from this reader.

Two further questions concern different records. The counting procedure in Theorem 34.4 counts distinct terminal label words per leaf. Summing over leaves counts pairs of a leaf occurrence and a word. A word reached at two leaves then contributes twice. When only $L$ varies, each schedule stays legal as obligations weaken, giving a safe interval from first feasibility up to but excluding first failure, possibly unbounded or empty. The perturbation procedure instead retains even idle attempts to price changes to attempts and opportunity times.

## Which public clocks realize this experiment?

Fix apack-clock revision `47c192152f040a6dedfd7d94dd865e4c47903510`. Use a fresh running `ClockController` in the deadline or exact profile, or the duration profile for relative delays alone. The following correspondence concerns ordinary injected readers and a [controlled provider](../reproduction/clock/provider.mjs).

### Injected service

Set both sources to zero, call `clock.now()` and register at most 10,000 distinct labels at zero using `after` or `until` with positive arguments. In units of a common tick $g=2^p$ milliseconds, integer $-1074\le p\le0$, use integer arguments at most $2^{40}$, nondecreasing active samples in $[0,2^{40}]$ and wall samples in $[-2^{40},2^{40}]$. Supply ordinary numbers with canonical zero, raw monotonic input equal to active time, no suspension or separate high-precision reader.

Set both inputs before each mandatory `clock.now()` and hold through all operations. Retain the cancellation handles and the post-service client cuts above. At an attempted slot invoke the current live timer or turn once on a later turn if present. Skipping preserves it. Require normal nonreentrant provider operations, idempotent cancellation, ordered turns, successful checkpoints and no stale wakes, interference or additional actions. Close after observation.

**Claim.** Every mask gives the same ordered deliveries by epoch, inspections and verdict as the compiled batch.

In tick units all relevant deadline differences and projections are integers of magnitude at most $2^{42}$. Scaling represents them exactly even at the smallest subnormal spacing. Each job gets at most two tickets, so 20,000 suffice. Thus ordinary samples and priority comparisons implement projection exactly. Additional looks see the same inputs. Once no unresolved jobs remain, a wall-only read need no longer update the placement boundary.

Between operations nonempty work has one current request. Initial insertion arms it. Reconciliation retains a queued turn or arranges a turn for due work or a timer for future work. Insertion, promotion and cancellation preserve a request or reconcile again. A turn can remain after the queue empties. Invoking a current request clears its status, polls as needed, removes at most the first due job and rearms for remaining work. Even an early wake can therefore consume a request without delivering. Nominal timer rounding cannot decide which head runs under this protocol.

Induction over slots now couples attempts and skips. Equal deliveries force equal withdrawals. Waiting equals registrations minus distinct labels delivered or withdrawn. Filtering by either extra service promise preserves the correspondence. When a simulator controls these offers and receives exactly the specified disclosures, it can realize each chosen count by attempting that many slots first. Conversely every such controller strategy induces counts. These promises impose conditions on schedules and give no native timer guarantee. The source walkthrough links each arming and ordering step to the pinned code.

### Awaited advances

Keep those registrations, set both samples to $t$ ticks at epoch $t$, $1\le T\le2^{40}$, and start the corresponding `TestClock` at wall zero. Await one `advance(g)` at a time, then read and act. Use a positive safe integer `maxSteps` at least $\max(1,n)$ and successful barriers.

This realizes punctual delivery. From $(t-1)g$ the goal $tg$ and travel by $g$ are exact. No crossing lies strictly inside the step. The drivers process pending turns and recompute the first eligible coordinate from remaining heads. At a wall crossing the projected coordinate exceeds the preceding boundary, preserving registration order within ties. Rearming drains each tie before return within the step cap. Induction gives the same client cuts as offering enough slots at every release and using all of them.

The distinction matters even on this grid. Change the retry to delay 2, keep wall expiration at 1 and allow individual delay one epoch. The punctual driver delivers expiration at 1 and the client cancels retry. With opportunities at 1, 2, 2 the injected controller can skip at 1 and deliver both at 2 before intervention. Expiration meets its deadline. The public traces show exactly which additional choice made the retry possible.

