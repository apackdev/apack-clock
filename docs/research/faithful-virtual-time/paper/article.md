# What a Virtual Clock Must Preserve

*The foundations of faithful virtual time*

**Angel J Santiago** · Independent Researcher · [ORCID 0009-0002-9831-4800](https://orcid.org/0009-0002-9831-4800)

Research edition 49 RC1 · 16 December 2026 · Awaiting peer review

**Abstract.** A program reads zero from a clock and discards it. Returning a stored zero instead can make every virtual test pass while the original program can still retry an expired request. What makes virtual time faithful? For an integer time service we characterize exactly which serial histories have identical futures. For a finite client that can cancel work after observing deliveries, we ask which decisions must remain possible together. With the same two attainable verdicts, the minimum preview needed to reproduce the reference decision is how much earlier the virtual side must commit, or zero if it can wait. With three, even the frequencies of all sequences of remaining verdict sets can agree while replay fails. We realize this separation on two `apack-clock` controllers. We also exhibit identical public request traces on opposite sides of a strict deadline. In a commissioned challenge, six of fourteen qualifying clients that passed a punctual test could fail under an admitted schedule. Simpler exact methods matched the proposed checker on every question.

## 1. The discarded zero

In `apack-clock` [1], a JavaScript program receives a `Clock`. Its host owns the `ClockController` and the sources of time and wakeups. The matching `TestClock` runs that same controller with virtual sources. What can a passing test still miss?

A request expires at wall time 1. A retry is due after one unit of active time. For now count the retry callback itself as the action. **No retry may run at or after expiry.** Later we will separate running the callback from sending the request.

Active time counts progress while the clock runs. Wall time may jump or stall. All three profiles offer active delays. For this first example we also need wall targets, available in the deadline and experimental exact profiles.

Start at active and wall zero. Read the wall and keep the answer. Register expiry W with `until(1)`, then retry R with `after(1)`. Each callback only appends its letter to a log. Withhold service. At active 1 the wall still reads zero. The program calls `now()` and throws away the result. A proposed wrapper supplies the stored zero instead.

Move to active 2, wall 3. Hold both fixed for two epochs. Each begins with a wall read and offers one opportunity to run one due callback. Either opportunity can be skipped. The client regains control after all opportunities in each epoch. We call that point a cut. After the first epoch, cancel R if W has run. After the second, report whether R ever ran. Every delivery here is after expiry.

Predict the first letter. Does it matter which zero the program discarded?

## 2. The first letter

A wall target and a delay belong to different time scales. The deadline and exact profiles of `apack-clock` [1] reconcile them using the history of wall observations. In our experiment, when a wall target $x$ is first seen to have been reached, take the active time $a$ and the greatest observed wall value $S$. Project the target back along active time by the observed overshoot,

$$
p=a-(S-x).
$$

Let $C$ be the active time of the **previous** wall look. If $p\le C$, use $C$ and issue a fresh ticket. Otherwise use $p$ and keep the original ticket. Earlier deadlines win, then older tickets.

Here $p=2-(3-1)=0$. With the stored answer, $C=0$. W comes before R, whose deadline is 1. With the real look, $C=1$. W ties R and loses because its new ticket is younger. In either case the read at active 1 returned zero. **The read changed the lower bound on where the clock could place W.**

Now change the driver too. Put both opportunities before the first inspection, retaining both wall reads. The slash marks the inspection. A dash means no delivery. The middle columns try just the indicated opportunity, even when both occur in the same epoch.

| Read at 1 | Slots | Neither | First | Second | Both |
|---|---|---|---|---|---|
| Real | Split | –/– | R/– | –/R | R/W |
| Stored | Split | –/– | W/– | –/W | W/– |
| Real | Early | –/– | R/– | R/– | RW/– |
| Stored | Early | –/– | W/– | W/– | WR/– |

Take the first row as reference. Change only the read. Every run now passes. Either W causes cancellation or there is no opportunity left for R. The reference can fail on its first opportunity.

Restore the read and move only the second opportunity. Both verdicts return. But when the reference skips its first opportunity, it still has a choice. The early driver has spent its last chance to choose. Can it reproduce the reference as the schedule unfolds?

These are prescribed opportunities on injected controllers. The stored answer is a hypothetical substitution, absent from both pinned controllers. The ordinary test driver has a different contract, examined in §6.

## 3. What follows from a pass?

Fix the outside inputs, the program, the points at which it may act and a terminal observation. In §1 the observation is a single bit. Write $H$ for the set of reference verdicts and $V$ for the virtual set, including every legal choice under each service contract. Require both to be nonempty. Fix the acceptable set $G$ from the application rule independently of the comparison.

**One virtual run** establishes membership of its verdict in $V$. A passing run also puts that verdict in $G$. **Universal virtual success** means $V\subseteq G$. Reference success means $H\subseteq G$.

**Transfer.** Universal virtual success implies reference success for *every* choice of acceptable set exactly when $H\subseteq V$. Inclusion suffices by transitivity. For necessity take $G=V$. One omitted verdict can defeat the inference. A single virtual pass supplies the universal premise when virtual behavior at this observation is known to be unique.

For virtual failures to transfer uniformly the reverse inclusion $V\subseteq H$ suffices and is necessary. An extra virtual verdict fails the test $G=H$ while the reference passes.

For a particular requirement there is less to prove. Given universal virtual success, it remains to show $H\setminus V\subseteq G$. Two drivers could retain different acceptable items and still meet a rule requiring one item to survive. A rule naming the survivor would change the conclusion. Conversely two drivers that always retry the expired request agree exactly and both fail.

This direction of inclusion matters. Testing conformance can ask whether each observed implementation output is permitted by a specification [3]. To expose every possible reference failure in virtual tests we ask whether the virtual side offers enough behavior. Calling the reference “production” requires independent grounds for its inputs and scheduling assumptions. Nothing in the set argument supplies them.

**Replay** asks more. A simulator must select a legal virtual run as information arrives. It may choose different deliveries if it reproduces the specified verdict. Matching the complete callback log would be a stronger obligation. For instance, the last row of §2 can reproduce either reference verdict, yet it can never deliver R first.

First allow an experimenter to ask any next question of the clock. Then fix the program and give the driver control over opportunities. Finally ask what information that driver needs when it must act.

## 4. Which histories may a clock merge?

Use exact integers, one running clock and serial operations. Histories start with no jobs, no used names and no wall reading. Fresh labels are unlimited. Tickets increase strictly. An experimenter may read active time $a$ (initially zero), advance it by a nonnegative amount without service, or count all live labels. A wall look at any integer sample returns and updates the running maximum $S$, initially absent. Every look sets $C=a$ after processing the newly reached targets in order of target and then ask ticket.

A delay $d\ge0$ enters the admitted queue at $q=a+d$ with a new ticket. Asking for wall target $x$ first looks, then takes a ticket. An already reached ask enters at $a$. The rest wait unresolved. Service looks if any asks are unresolved, then removes and reports the first admitted label with $q\le a$, or reports idle. Cancellation removes a label wherever live, silently tolerating absence. Registration returns its label. Reusing a name causes permanent refusal, with a distinct refusal response. Invalid numbers on fresh names return an error without other effects. Advances and cancellations acknowledge. Callbacks have no effects.

In this model delay registration and cancellation do not read the wall. A public controller may poll while arranging a wake, even after cancellation. Include that poll in its actual position. In both wall-capable controllers here the delay has already entered the queue when its registration triggers a poll.

Two histories are equivalent if every common continuation gives the same responses [4].

**Theorem 1.** Under the projection rule of §2, retain $a,S$, all used names, the ordered list $D$ of due labels, the ordered future list $F$ with deadlines, and the unresolved list $U$ with targets in target and then ask order. Retain the bit $z$ meaning $U\ne\varnothing$ and $C=a$. For each admitted $i$ and unresolved $j$, retain a threshold using their tickets $t_i,t_j$,

$$
T_{ij}=\begin{cases}
-\infty & q_i\le C,\\
q_i-\mathbf{1}[t_i<t_j] & q_i>C .
\end{cases}
$$

Equality of these descriptions is necessary and sufficient. Refusal has its own description.

**Why sufficient.** When $j$ is reached it goes before $i$ exactly if $p\le T_{ij}$. Any old deadline at or below $C$ beats a fresh ticket there. Above $C$ every clamped projection wins and an unclamped tie favors the older ask. On integers a strict upper test costs one unit. Reached asks preserve their order, since only a prefix clamps. Thus we can merge them into $D$. All due rows then become $-\infty$ against surviving asks. Future rows restrict to those asks. Set $z$ according to whether any remain.

## 5. How to tell two pasts apart

Finish the update argument. A positive advance moves newly due work to $D$ in order, retaining its thresholds and clearing $z$. A new delay has threshold equal to its deadline against each ask, except a zero delay with $z$ set gives $-\infty$. A new unresolved ask follows a look, so its column has $-\infty$ on $D$ and $q_i-1$ on $F$, and sets $z$. An immediately admitted ask joins the tail of $D$. Deletion restricts the description and clears $z$ if $U$ empties. These operations give every response and successor.

**Necessity and length.** Given two unequal descriptions with $n$ distinct live labels in their union, at most $n+1$ actions suffice to separate them, using at most one service. Read active time to test refusal or its value, register to test a used name, look low to test the maximum, or count to test population. For different live sets of equal size cancel a label in the difference and count.

Once these fields agree, isolate one label by cancelling the rest. Serve at the common maximum (zero if absent) to test readiness, advancing to the earlier disputed future deadline if needed. This also separates a future deadline from an unresolved ask. Serve at the smaller target for unequal asks. An inverted order among ready labels or tied deadlines or targets is visible by isolating the pair and serving when both qualify.

For $z$, isolate an ask $j$, add a fresh zero delay and serve at $x_j$. The delay wins exactly when $z$ was set. For unequal thresholds isolate $i,j$. Advance if needed to $A=\max(a,q_i)$, common since a due $i$ needs no advance. Pick $p$ equal to the larger threshold and serve at $x_j+A-p$. Since $p\le A$, this reaches $j$ and only one threshold admits it ahead of $i$.

For $n\ge1$ each isolation uses at most $n-1$ cancellations and two further actions. The bound is sharp. Put $n-1$ zero delays ahead of a delay of one versus two. Every blocker must be removed separately, and a positive advance and service are necessary. At $n=0$ one query can still be needed.

**Test for a discarded read.** If the only change is from $C_0$ to $C_1$ with $C_0<C_1\le a$, a distinction exists precisely with unresolved work and either an admitted active deadline in $(C_0,C_1]$ or $C_1=a$. These change a threshold or the bit respectively. R lies in that gap.

The boundary belongs to this placement rule. In a comparison policy that sets newly reached targets aside for placement at service, the corresponding description keeps that pending list and drops both thresholds and bit. The [serial proofs](README.md) cover that policy separately.

## 6. What a driver makes possible

For $n$ labels in registration order with delays one or two, all $2^n$ assignments are distinguishable by isolation. Now advance once to 1, offer one optional dispatch and ask only whether label 1 ran. A delay of one permits either answer because label 1 wins ties. Two permits only no. Two descriptions suffice for this client.

**Change of model.** Keep the client’s memory and all earlier commitments. Fix a batch registered at zero, the entire tape of active and wall readings, and a calendar of opportunities. A mandatory look precedes each epoch's slots. After all slots there, a finite deterministic client can inspect deliveries and withdraw labels. There are no new jobs or interventions between slots. Under these conditions one can first compute releases and priority ignoring withdrawals. Deletion preserves the order of survivors. With identical samples throughout an epoch, extra looks there move no further boundary. Exactly the number of deliveries in an epoch determines which eligible heads ran.

The [calendar note](calendar.md) proves this correspondence at [1] for bounded integer inputs and ordinary injected sources. Each attempted slot wakes the current timer or turn once if present. No other deliveries or competing jobs intervene.

The procedure finds all verdicts in polynomial time on an explicit inspection tree. Freeze withdrawals along a path. A yes requires delivery by that cut. A no forbids it through the cut, leaving the job able to block others. Check all obligations through the horizon, even after a verdict. A job already due enters at epoch 1 for new promises. Earlier commitments keep their original deadlines and require separate accounting. Reject infeasible calendars before inferring safety.

**What the ordinary driver promises.** Change to unit steps from zero, with equal wall and active readings. Keep wall expiry at 1 but move retry to 2. Inspect after each awaited step. On either matching deadline-capable `TestClock`, `advance(1)` drains due work before returning, assuming successful barriers and a sufficient step allowance. W runs at 1 and the client cancels R.

The provider can also admit service later. Give one slot at 1 and two at 2. Skip at 1. The client sees no W and leaves R live. At 2, W runs and then R runs on another turn before inspection. The calendar note makes precise why this is a legal injected execution. Neither the ordinary step nor the injection predicts native scheduling frequencies. If an idle wake consumes a different sample, the held-input argument no longer applies.

### Can the default clock miss the same retry?

Remove the wall target. Use only `after` on the default package. Now expiry E is an **active** deadline at 1 ms. R is due at 2 ms. Keep the rule that expiry must prevent retry, and the same two inspection points. The following is the whole punctual test.

~~~js
import { TestClock } from "@apackdev/clock/testing"

const driver = new TestClock()
const log = []
try {
  driver.clock.after(1, () => log.push("E"))
  const cancel = driver.clock.after(2, () => log.push("R"))
  await driver.advance(1)
  if (log.includes("E")) cancel()
  await driver.advance(1)
  if (log.includes("R")) throw new Error("Expired retry")
  console.log(log.join(""))
} finally {
  driver.close()
}
~~~

The test prints E and passes. Now replace only the driver. Keep active and wall readings equal to the epoch, and offer three independently skippable slots. Each surviving job must run within one epoch of eligibility if its deadline falls at or before its withdrawal. Withdraw leftovers after service at 2. There are seven legal schedules per row. Skipping all three would break the promise to E.

| Slots | Skip first, try both others | Schedules with R |
|---|---|---|
| 1, 1, 2 | E / – | 0 of 7 |
| 1, 2, 2 | – / ER | 1 of 7 |

In the first row E either triggers cancellation or takes the last slot. In the second, E can meet its deadline at 2 yet arrive too late for the client to act. The slash marks the inspection. After withdrawal each controller reports zero waiting jobs. A queued host turn can still run idle.

The [runnable comparison](companion/guide.md) gives the same result on all three profiles. Each uses its own matching test driver. Moving **one** slot across the inspection makes the difference. Even perfect arithmetic leaves this choice of service open. Conversely, arithmetic alone can change a verdict when service stays punctual.

### Can splitting an advance release a callback?

Keep only R, with no wall target or intermediate client action. Leave the integer grid. Use fresh active test drivers from zero, a sufficient step allowance and a callback that only records delivery. Let $g=2^{-52}$ ms, the gap between adjacent JavaScript numbers just above 1. Schedule R after $1+4g$ ms. Request a total of $T=1+3g$ ms. All inputs below are exactly representable.

| Awaited increments | Default and deadline | Exact |
|---|---|---|
| $T$ | Pending | Pending |
| $1,3g$ | Pending | Pending |
| $1,3g/2,3g/2$ | Delivered | Pending |

The default and deadline drivers travel at least the requested duration and far enough to reach the rounded active target. Starting at 1, adding $3g/2$ lands halfway between $1+g$ and $1+2g$. Rounding to nearest with ties to even selects the latter. The next addition starts there and rounds up again to $1+4g$. The requested total is still $T$. R has run.

The experimental exact driver adds the supplied binary64 increments exactly. At the intermediate step its public monotonic reading can also say $1+2g$, but its next advance starts internally at $1+3g/2$. It ends at $T$, short of R. The same intermediate display concealed different states.

**Why three?** Compare only the final outcome with that of one advance. With two nonnegative pieces from zero the first is reached exactly. If their exact sum is a finite representable number, the second rounded target and the requested endpoint coincide. No extension is needed. Thus three calls are necessary and sufficient for a discrepancy here. This argument assumes successful calls, inert callbacks and no intervening operations.

Choose the profile before testing. The default and deadline drivers make a fresh wait due by the end of a matching advance while active under these assumptions. The exact driver preserves the supplied increment. Substituting its testing entry point for either of the others would hide the extra delivery. [The numerical example and proof](companion/guide.md) concern a boundary of the representation. They say nothing about how often that boundary matters in practice.

### Which combinations must a test cover?

Return to the integer calendar, holding its opportunities fixed. Give each job a last eligible epoch, inclusive of service. First use optional service, or require each job to run by its own deadline if that deadline falls within its eligibility. Observe a fixed client path and ask additional questions of the form “did this label run by that cut?”

**Pairs suffice on one feasible path.** Keep the complete sets of possible answers for each question and each pair. A proposed report is attainable if every singleton and pair occurs. This requires projecting from *all* legal schedules with all jobs present. Testing jobs two at a time could remove a blocker.

To see why, write a bit for each job at each slot saying it has run by then. The bits increase with time. A later job's delivery implies that each predecessor still eligible had run by the preceding slot. Forced answers and individual deadlines fix bits. These constraints are implications and constants, so complete records and their projections are closed under union and intersection of positive bits. Intersect all records containing a requested yes to get the least such record. Pair agreement ensures that this record contains no unwanted yes. Unite these least records, starting with the intersection of all records. The result is exactly the requested report. The calendar note verifies the slot constraints and shows why the path must be retained.

Singletons fail already with two jobs. A and B are released at 1 in that order and retire after 1 and 2 respectively. One optional slot at each epoch permits B alone. Both slots at 1 exclude B alone. Each job separately can run or stay silent on either calendar.

**Change the promise.** Suppose each binding window needs some delivery, possibly of another job. Now a demand can be a disjunction. With $n\ge3$ jobs the smallest distinguishing observation can require $n-1$ terminal labels even when one opportunity moves by just one epoch. In the sharp family the delay grows with $n$. The [construction](calendar.md) adds exactly one outcome, B alone. Hide any other label and the common outcome containing that label and B conceals the difference.

## 7. How long can a test wait?

Return to the discarded zero. A simulation of the split driver sees the first count, zero. The retry may still run. How much more must the simulator see before choosing service?

Consider known finite models with a common horizon $T$. Each has a nonempty set of legal delivery-count words, each with a determined terminal verdict. At epoch $t$ the reference reveals its counts through $\min(T,t+\delta)$ before the simulator irrevocably chooses the next virtual count. It controls legal service and can remember the disclosures. **One strategy must match the verdict for every reference word.** There is no obligation to copy the counts. Preview $\delta$ measures disclosure in epochs, even when elapsed time is zero.

**Theorem 2.** An unavailable reference verdict makes replay impossible. A covered constant reference needs no preview. When both sides use the same two verdicts and attain both, let $d$ be the first depth at which *every* viable prefix determines its verdict. Then the minimum is

$$
\delta_*=\max(0,d_H-d_V).
$$

**Proof.** Equivalently, $d$ is the latest first differing position of two complete words with different verdicts. If $d_V+\delta<d_H$, a witnessing reference pair looks identical through the disclosure at $d_V$. The simulator must have committed to a single verdict for both. Conversely take a virtual pair splitting at $d_V$. Follow its common prefix. At the split the disclosed reference prefix already tells us the verdict. Take the corresponding continuation. The pair and the rule are chosen before the run.

With two named verdicts this gives exactly $T+2$ classes under mutual replay without preview. The binary hierarchy has classical antecedents [5, 6]. There are two constants and one class per split depth. A single optional job due and retired at a chosen epoch realizes each depth. This classifies experiments. Computing the depth and executing a strategy are separate costs.

In §2 the split reference has $d_H=2$ and either early driver has $d_V=1$. A single epoch of advance information is necessary and sufficient. In the stored, early case, select WR to reproduce a retry or skip both slots to reproduce quiet. The stored, split case has lost retry entirely. No amount of information can recover a missing verdict.

To find the split on a calendar, pair paths ending in different verdicts. Discard prefixes without legal completions. Follow equal counts while both paths can finish. The longest such length plus one is $d$ after maximizing over path pairs. The calendar note computes it in polynomial time on explicit inputs.

Our game fixes one client and matches its verdict. Strong observational refinement [9] quantifies over programs and schedulers. A win here gives no general replacement guarantee. What changes with three answers?

## 8. The same zero, three verdicts

Keep W, R and the disputed read. **Change the program.** At registration add four more jobs with delays 3 through 6. In epochs 1 through 5 set active time to the epoch number plus one and wall time to 3. Look, then offer one optional slot. After epoch 1 retire **both** W and R, regardless of delivery. Thereafter retire each new job at its due epoch. Each of the 32 five-bit delivery-count words is legal on each clock.

At the end the program returns A, B or C. Receipt of R selects row F, otherwise G. An attempt in epoch 1 delivers R with the real read and W with the stored answer. Skipping that slot selects G on both. Bits 2 and 3 select the column.

| Row | 00 | 01 | 10 | 11 |
|---|---|---|---|---|
| F | X | X | Y | Z |
| G | X | Y | X | Z |

The entries are $X=(AB,AC)$, $Y=(AB,BC)$ and $Z=(AC,BC)$. Bit 4 chooses a pair and bit 5 a letter in that pair, zero first. For example, 10110 gives A with the real read and B with the stored answer.

**Count every future.** For each word record the set of letters still possible after each prefix. On both clocks it is ABC from the empty prefix through cut 3. At cut 4 it is a pair. AB ends in A six times and in B six times. AC likewise gives six of each. BC gives four of each. These are identical frequencies of complete records. The record omits which count prefix led to which continuation.

**Try to play.** Let the real reference begin 11. It can still choose Y or Z. The stored version has already selected a half of G. Either half lacks one of Y and Z. Demand the missing entry. Whatever the simulator takes instead, demand a pair missing from that entry, then a letter absent from its chosen pair. Against any fixed strategy these choices specify one legal input word on which it loses.

One epoch of preview suffices. Before replying in epoch 2 the simulator has seen bit 3. If the reference delivered first, exchange bits 2 and 3 to select the same entry in G. Otherwise copy them. Copy bits 4 and 5. In reverse, skip first on the real clock and copy the rest. The lost information was which choices could be kept **together**.

## 9. The cost of preserving a choice

Every grouping of the three letters into two nonempty classes admits immediate replay both ways. Some available pair crosses the grouping, so the last split is always at epoch 5. The policies may differ. Requiring a single policy for all groupings would recover the impossible three-letter task.

This example is shortest under specific conditions. With at most three letters, full binary count trees and identical records as in §8, four free epochs suffice for failure in both directions. The example in §8 fails only forward. If skipping first leaves identical subtrees, five are necessary and sufficient. Here is why the extra epoch matters. Remove the common root observation and subtract the shared skip histories. At depth four or less the remaining children have at most three epochs and equal records. They can answer each other. The [proof of the three-epoch bound](choices.md) includes the case where both children retain every letter.

**What to keep instead.** At zero preview, every reference child needs some virtual child able to answer it recursively. Only final letters must be equal. A virtual child can be discarded if another can answer all its challenges. Keeping the maximal alternatives up to mutual replay describes exactly the distinctions needed for comparison against every other experiment. This is ordinary simulation on a tree with one common step action [7]. Dropping multiplicities from §8 gives possible futures trace equivalence on this encoding [8].

Two quantitative limits help locate the difficulty.

* With three letters and one optional slot per epoch, even **one** common histogram of remaining sets admits $2^{\Theta(2^T)}$ mutually incomparable types. The clients may grow exponentially. This counts experiments, without a lower bound on a controller's memory.
* For every fixed preview, deciding replay is PSPACE-complete even with those histograms equal. One construction moves a single opportunity by one epoch. Another changes just one active sample in a slotless epoch, representing a bypassed wall read while retaining every compulsory look. The inputs are growing explicit calendars and a common explicit tree inspecting receipts at the end. An expanded chronological tree would allow a straightforward backward comparison at zero preview.

The [technical note on choices](choices.md) gives the constructions and proofs. These results explain what an observation can miss. They leave open how often it matters in programs people actually write.

## 10. What the tests could distinguish

Our experiments used selected programs, supplied inputs and explicit judgments of correctness. A successful forecast of a bad outcome counts as a correct forecast and a failed application. The [evidence record](evidence.md) gives the assignments, exclusions and controls.

**Detection.** In an earlier study, 192 shared programs detected five of eight eligible changes to the service. Three escaped. Nine more requests repeated earlier work and one lacked a determinate required order. There were no alarms in six equivalent rewrites. The strong detection target failed. Later distinguishing histories explain the misses. They contribute no detections to that test.

**Agreement.** In an editor study the original protocol produced 384 correct runs. After controlled changes, both profiles published the same wrong result in 252 of 768 paired comparisons against the original requirement. In 308 of 504 changed runs the recorded clock observations at the designated cuts all survived. A shared error in deciding what to publish can survive a successful comparison of clocks.

**Assigned service.** In a separate set of 224 comparisons, all agreed under punctual delivery. Assigned host opportunities changed 68 decisions across 30 of 96 scenarios, and another 92 traces without changing the verdict. Those schedules were chosen. No eventual progress or native latency bound follows.

**The cost of synchronous resume.** When 4,096 wall deadlines had been reached with a turn queued, synchronous resume took longer on the exact controller. The median of eight within-pair differences of five-call medians was +847,520 ns for exact minus deadline on the recorded M1 Pro with Node 24.16.0. The interval includes the whole synchronous operation. It isolates no particular queue update.

Across the wider grid, none of the process medians exceeded 16.7 ms. Nineteen of 2,160 individual calls did, with a maximum of 21.033417 ms. The experiment measured neither missed frames nor a tail probability. Implementation costs and a specification of what must be remembered answer different questions.

### Can a 110 ms reply win a 100 ms timeout?

The Experiment C client in [2] races a transport promise against `clock.sleep(100)`. A timeout cancels the attempt. After 50 ms of backoff the client may try once more. A caller may abort. The client sees `now`, `monotonic`, `after` and `sleep`. New registrations and promise reactions put this case outside the fixed-batch theorem.

**Predict the payload.** Start at active 0. Deliver reply 1 at 110 even if cancelled, and reply 2 at 175 if its attempt started. Times are active milliseconds. Compare ordinary steps with injected service. At 110 in the last two rows, run the first event and its promise reactions before offering the other. In all injected runs offer service again at 150 and 160, even if early or idle.

| Service | Timeout | Retry starts | Accepted attempt | Reply age |
|---|---|---|---|---|
| Ordinary steps | 100 | 150 | 2 | 25 |
| Wake at 100 | 100 | 150 | 2 | 25 |
| Wake first at 110 | 110 | 160 | 2 | 15 |
| Reply first at 110 | – | – | 1 | 110 |

In both delayed runs the timer is due at 100 but still waiting at 110. If the reply wins at 110, its reactions cancel that timer. If the wake wins, backoff starts at 110. Both runs succeed. They return different payloads.

**When does age matter?** The retained monitor accepts both outcomes. Add a requirement that delivery precede age 100 on the attempt's active timeline. Only the last row fails. At authorization, check the attempt identity and the recorded delivery age. If the limit applies to use, measure age then. Delivery at 99 with acceptance at 110 meets only the delivery rule. Equality at 100 fails a strict limit. The readings and differences on these integer tapes are exact.

The [worked case](companion/guide.md) adds stale reply, abort and suspension controls. Waiting registrations and tracked sleeps were zero at observed settlement and final check in all 21 runs. These counts cannot certify transport cleanup. The monitor accepted a substituted abort reason in a separate control. The scripted transports use real promises. They give no estimate of native scheduling frequencies.

### Can a timestamp settle the deadline?

Return to the exact controller of §6. It uses the underlying active coordinate to determine when a delay is due. The client reads a binary64 projection of that coordinate, rounded to nearest with ties to even. Can a caller use those readings to enforce the same strict age rule?

**Two replies, one record.** Let $u=2^{-46}$ ms. Keep the wall at zero. Start an attempt at active time $64+u$ and suspend immediately. Resume at raw monotonic time 128. The suspended span contributes nothing to the age of the attempt. Withhold timer service and deliver the first reply at one of two raw readings. Hold that reading through acceptance.

| Quantity in ms | Just early | Exactly due |
|---|---:|---:|
| Raw reading at reply | $228-2u$ | $228$ |
| Exact active age | $100-2u$ | $100$ |
| Exact active coordinate | $164-u$ | $164+u$ |
| Public reading at reply | $164$ | $164$ |
| Difference of public readings | $100-u$ | $100-u$ |

Neighboring binary64 numbers at 164 are $2u$ apart. Both coordinates are halfway between neighbors and both round to 164. The starting value is representable. Subtracting it gives $100-u$ in both cases. **The entire recorded request traces agree.** Both attempts succeed. Yet only the first delivery is strictly before age 100. No function of that record alone can decide the rule on both runs.

In a separate check, arm an inert 100 ms timer instead of starting a request. Offer a wake at the same two endpoints. Only the boundary timer fires. The clock kept the distinction that the application needed.

Subtraction can also refuse a timely reply. Without suspension start at $2^{-48}$ and finish at 100. Both readings are exact. Their difference rounds to 100 while the timer is still pending.

**What to require.** Name both the event and its time scale. A rule on displayed readings can use those readings. A strict rule on underlying time needs enough precision to settle the boundary. If both answers fit, an exact decision is unavailable. Declining an ambiguous reply avoids accepting a late one but can lose a timely one. These constructed cases establish possibility only.

### A passing test that never needed the recovery

A source control panel misses a file edit during startup. A later edit is reported by name. A broad report follows. We ran the Git watcher and repository with real Git reads, supplied platform events and a duration `TestClock`. Compare two clients that establish a clean baseline immediately before or immediately after opening the watch.

Opening marks the whole snapshot stale. A baseline taken before opening leaves that invalidation outstanding. The named report triggers a whole read and discovers both files. A baseline after opening consumes the invalidation. The named report can now refresh just the second file.

In the first context the named report arrived at 293 ms and the broad one at 1,112 ms in both arms. Forwarding the broad report left both screens correct. Omit forwarding while still checking for changes. All eight pre-open displays remained correct and all eight post-open displays were stale. Only the latter needed the recovery being tested.

| First context | Baseline before opening | Baseline after opening |
|---|---|---|
| At 0 ms | Clean | Clean |
| Named report at 293 ms | Both edits | Named edit only |
| Broad report forwarded | Both edits | Both edits |
| Broad report ignored | Both edits | Named edit only |

The last two rows are alternatives at the same time. In the omission arm the watcher still reports and the client still checks. Only the step telling the repository that any file could have changed is missing.

In each pair the clean initial display, subsequent watcher reports, waiting counts, checkout truth and first change flag agree. A deterministic observer given only those fields has to predict the same result twice. The omission controls require opposite answers. For these paired cases a single extra bit suffices.

**Was the missed file already visible?** The answer depends on a client action outside the clock. This consumer uses asynchronous Git work and a supplied environment. Its results do not establish a correspondence theorem for arbitrary clients.

## 11. Could a simpler method have done as well?

Eight AI sessions in a shared workspace produced 24 clients, 16 assigned and eight open. Each supplied a reference, a punctual driver and an alternative. We asked about reference safety and, for each driver, verdict coverage and immediate replay. These 120 judgments share programs and policies. Six submissions repeated earlier logic and lost credit. Local records preserve the sequence of work without independent timestamps.

| Punctual comparison | All clients | Qualifying families |
|---|---|---|
| Clients | 24 | 18 |
| Punctual passes | 20 | 14 |
| Passes with an unsafe reference | 9 | 6 |

Among the fourteen qualifying punctual passes, five references had both safe and unsafe outcomes. One failed on every legal schedule. Among all 24 clients, four agreed on a forbidden verdict. Twice both sides passed with disjoint verdicts. These counts estimate no population rate.

**Two different gaps.** Of four clients assigned to mix acceptable and forbidden reference results behind a punctual pass, one qualified. Of four assigned to pass safely while omitting a reference result, two qualified. Each group needed three. Those two omissions met a separate minimum of two. Their alternative drivers covered every verdict yet could not match the named result immediately.

Resolution required 22 complete eligible families. We had 18. Advantage also required a lead of two. **Adequacy, resolution and practical advantage all failed.** The checker and both exact rivals each scored 120 of 120. A proof checker accepted all 120 certificates. Enumeration and forward dynamic programming used less median CPU. After scoring, a shortcut using completed runs and split times settled all 48 replay questions. None needed §8. Later constructions cannot repair the trial.

In a rehearsal with every reference opportunity attempted, five qualifying misses already failed. Only C5 needed a change. Its programme guide must stay visible. On the Live branch, skipping the last opportunity or moving it from epoch 5 to 4 opened the full player instead of playing inline. All three methods solved all nine eligible passing starts. Against each rival the checker needed one net win and one win within a stricter CPU limit. It had neither. We stopped.

Forward search used less CPU, elapsed time and peak memory than the path method on all 24 archive inputs and 31 controls, one cold run apiece. The original calendars allowed at most 64 masks. Whether developers would benefit on harder applications remains open.

### What does the application need to match?

Consider a restore in the challenge. Use the warm mirror if its settling timer has been reported by the inspection in epoch 3. Otherwise use the archive if its window has opened by epoch 6. Without either report the restore fails. Both sources are acceptable. Does the virtual driver need to know which one will win?

On the reference side the mirror can still become available at epoch 3. The alternative must take its last chance to obtain the mirror receipt at epoch 2. To choose the same source it needs one epoch of preview. To reproduce just the successful restore, one fixed successful archive run suffices. The difference matters to a caller who takes a later action based on the source.

**Change the observation alone.** After scoring we kept every schedule and client fixed and repeated the game twice, once for the submitted result and once for membership in the client's acceptable set. The rows count all 24 alternatives. A missing result defeats every amount of preview. Each remaining comparison either requires advance information or succeeds immediately.

| Observation | Missing coverage | Needs preview | Immediate |
|---|---:|---:|---:|
| Named result | 4 | 4 | 16 |
| Pass or fail | 3 | 0 | 21 |

Four of 20 covered alternatives needed preview for the named result. Two of 14 did so among qualifying families. Both qualifying references had two results. All four cases were assigned safe omissions. The restore, worker allocation, quantity stepper and publication cases needed 1, 2, 3 and 1 epochs respectively. Every reference run in those four cases passed, and each alternative offered a passing run. Hence all four could match the pass bit immediately. Universal success of the alternative does not follow. The worker allocation case also allowed a run without a base worker.

In this sample, whenever the alternative covered the reference at the level of pass or fail, it could also match that bit immediately. The [evidence record](evidence.md) gives the retrospective comparison. It leaves all original scores intact. A test designer still has to justify which outcome the next decision needs.

## 12. Should the request be sent?

Return to the initial batch, the real read and the split opportunities. Suppose R is a chance to reconsider. **Change the action we judge.** At the final cut the client must send exactly when R has run and no observed wall reading has reached 1. Observed expiry is permanent. As experimenters we vary only the two raw wall samples, holding active time at 2 during service.

| Wall samples | R ran | Send required |
|---|---|---|
| 0, 0 | 3 of 4 | 3 of 4 |
| 3, 3 | 3 of 4 | 0 of 4 |
| 3, 0 | 3 of 4 | 0 of 4 |
| 0, 3 | 3 of 4 | 0 of 4 |

Counts enumerate four schedules per row on each of the two wall-deadline profiles. In this controlled example the retry wins whenever service is first taken. A final `now()` on the same sample returns the observed maximum. Send exactly if the log contains R and this maximum is below 1. That is the rule by definition of the maximum. The [executable control](companion/guide.md) checked all 32 decisions against the supplied readings. Always suppressing the send fails three live cases per profile.

What if a rollback renews the request? With wall samples 3, 0 the current raw time is again below 1. With 3, 3 it is still above. For each schedule the recorded readings, deliveries and waiting counts agree across these two cases. When R ran, a rule using the final raw time would require opposite decisions. No function of this record can implement it. Nor can sampling alone establish what happened between observations without assumptions on the source.

A useful virtual test starts by naming the action. State what authorizes it, when the program can still prevent it, and which service choices are admissible on either side of that cut. Run a case in which the action is required. Then change one read or move one opportunity across the cut and predict the consequence.

The program discarded the zero. The clock had already used it. Whether that fact matters is decided by what the program can still do.

## References and research record

1. Angel J Santiago. [*apack-clock*, JavaScript time services](https://github.com/spankyed/apack-clock/tree/47c192152f040a6dedfd7d94dd865e4c47903510). Source revision `47c192152f04`. Duration, deadline and exact controllers and test drivers.

2. Angel J Santiago. [*What a Virtual Clock Must Preserve: Contracts and Conformance for JavaScript Time Services*](https://github.com/spankyed/apack-clock/blob/47c192152f040a6dedfd7d94dd865e4c47903510/docs/technical-report/manuscript.md). Research draft v3.5, 9 December 2026. Proposition 1, the observation examples and Studies C and E. We cite the checkout text.

3. Moez Krichen and Stavros Tripakis. [An Expressive and Implementable Formal Framework for Testing Real-Time Systems](https://opendl.ifip-tc6.org/db/conf/pts/testcom2005/KrichenT05a.pdf#page=5). TestCom, 2005, §2. Conformance after specified observable traces.

4. Jiří Adámek, Stefan Milius, Lawrence S. Moss and Lurdes Sousa. [Well-Pointed Coalgebras](https://lmcs.episciences.org/704/pdf#page=39). *Logical Methods in Computer Science* 9(3:2), 2013, §4.2, Lemma 4.6. Equality of response functions.

5. Victor Selivanov. [Wadge Degrees of Classes of $\omega$-Regular $k$-Partitions](https://arxiv.org/pdf/2104.10358#page=6). 2021, §§2.2–2.3, proof of Proposition 2.

6. Luca Motto Ros and Philipp Schlicht. [Lipschitz and Uniformly Continuous Reducibilities on Ultrametric Polish Spaces](https://arxiv.org/pdf/1302.1356#page=27). 2013, p. 27, discussion of clopen levels.

7. Ulrich Dorsch, Stefan Milius and Lutz Schröder. [Graded Monads and Graded Logics for the Linear Time – Branching Time Spectrum](https://drops.dagstuhl.de/storage/00lipics/lipics-vol140-concur2019/LIPIcs.CONCUR.2019.36/LIPIcs.CONCUR.2019.36.pdf#page=8). CONCUR 2019, p. 36:8.

8. David de Frutos Escrig, Carlos Gregorio Rodríguez, Miguel Palomino and David Romero Hernández. [Unifying the Linear Time-Branching Time Spectrum of Strong Process Semantics](https://lmcs.episciences.org/983/pdf#page=31). *Logical Methods in Computer Science* 9(2:11), 2013, Definition 4.29.

9. Brijesh Dongol, Gerhard Schellhorn and Heike Wehrheim. [Weak Progressive Forward Simulation Is Necessary and Sufficient for Strong Observational Refinement](https://drops.dagstuhl.de/storage/00lipics/lipics-vol243-concur2022/LIPIcs.CONCUR.2022.31/LIPIcs.CONCUR.2022.31.pdf#page=6). CONCUR 2022, Definition 3.4.

### Scope, record and assistance

This manuscript develops the time-service questions in [2]. The [supplement](README.md) gives the calendar algorithms, longer proofs, comparisons with prior work, evidence and an executable guide. The integer result in §§4–5 is a theorem about a model. Its separating sequences assume two known histories. They give neither a learning procedure nor a guarantee for arbitrary floating-point inputs.

The examples in §§1–2, 6, 8 and 12, the new request comparisons and the change of observation in §11 are retrospective. AI systems assisted in mathematics, software, experiments, internal review and writing. Reviewers shared a model family and access to research materials. Historical priority, independent human review and external replication remain open.
