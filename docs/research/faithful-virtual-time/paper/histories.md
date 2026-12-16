# A · Proofs for the two clock comparisons

[Article](article.md) · [Supplement guide](README.md)

The first comparison allows intervention between moving a source and dispatching a callback. It asks for every future response, even to an unsuccessful call. The second asks for a prefix of a single completed step, during which the caller cannot intervene. We give the assumptions separately because placing the same request in the two experiments exposes different information.

## A.1 · From a test to an inference

Fix the starting client and its memory, the policy for each next action, the horizon, and the cut at which each output is available. Fix a common external scenario, including a rule for resolving external choices in response to any permitted intervention, even one that does not occur in the recorded run. An operation may hold a source steady through all reads, or a tape may advance at each read. These are different experiments. Pair handles by their creation events. If one side cannot accept an action, specify a refusal or restrict the comparison domain. Include timeout and failure in the assessment when possible. A lost record is missing evidence.

Let $V$ and $H$ be nonempty sets of assessed results for this experiment under the allowed virtual and reference choices, respectively. Given acceptable set $G$, failure of $v\in V$ transfers precisely as that result if $v\in H$. The guarantee for every failing virtual result and every $G$ is equivalent to $V\subseteq H$. Choose the complement of a missing singleton for necessity. Likewise $V\subseteq G$ implies $H\subseteq G$ uniformly in $G$ exactly when $H\subseteq V$, by taking $G=V$. The first implication does not make a passing run exhaustive. If only a fixed predicate matters, two different unacceptable outputs may have the same verdict.

Two cautions follow.

* The assessor may discard what the client needed earlier. If a bit returned at the first cut controls whether the client cancels a retry, suppressing the bit before composing with that client can create impossible executions. Keep the full feedback until the choice, and carry any past-dependent verdict in a monitor.
* Coverage of completed outcomes need not supply a causal matching strategy. Let the simulator commit to a bit before the reference chooses one. For each reference answer there is a matching completed simulation. A reference that can see the commitment can always disagree. Further constraints would be needed for online reproduction.

For context see Lynch and Vaandrager, [*Forward and Backward Simulations*, Part II, 1993 revision, §4 and Theorem 5.17](https://groups.csail.mit.edu/tds/papers/Lynch/TM-487b.pdf#page=14), and Dongol, Schellhorn and Wehrheim, [CONCUR 2022, Definition 3.4 and Theorem 4.4](https://drops.dagstuhl.de/storage/00lipics/lipics-vol243-concur2022/LIPIcs.CONCUR.2022.31/LIPIcs.CONCUR.2022.31.pdf#page=6). We use only the elementary implications for assessed outcomes.

## A.2 · Exact serial experiment

The service is open and running. No act is implicit between stimuli. Initially active time $a=0$, the wall maximum $S$ is absent, and all lists and the set of consumed names are empty. At a cut after any finite prefix the client can supply any next legal stimulus. A look receives an arbitrary integer sample $w$ chosen independently of active time. An advance of any nonnegative integer consumes one action regardless of size. A service consumes one action including its conditional look. The client observes each response before choosing again. A dispatch reports one label and has no callback effects. A reported label is distinguishable from idle, refusal or error. Future agreement means agreement on **all** finite input words with the same inputs on each side. All arithmetic is exact.

Write the admitted queue as pairs $(q_i,t_i)$ indexed by label and ordered lexicographically, where $q$ is active deadline and $t$ a strictly increasing ticket assigned on insertion or retained as specified below. Sort unresolved asks $U$ by $(x_j,t_j)$, with integer wall target $x_j$. A look sets $H=\max(S,w)$, takes the prefix with $x_j\le H$ and records $S=H,C=a$ after processing it. Absence is below all samples. Before a look, any unresolved entry implies a defined $S,C$ and $x_j>S$. In processing the prefix use its existing order.

* **P.** Compute $p_j=a-(H-x_j)$. Admit at $p_j$ with the original ticket if $p_j>C$. Otherwise admit at the old $C$ with a fresh ticket.
* **B.** Append the reached labels to a separate list $J$. At service, after any look, admit all of $J$ at the current $a$ with new tickets in list order and clear $J$.

The input `after(i,d)` admits at $a+d$ for $d\ge0$. The input `until(i,x,w)` first looks at $w$, then inserts a new ask. If $x\le H$ it immediately admits at $a$ even under B. Both actions consume a fresh ticket and return the registered label. A name once registered is used forever. Attempted reuse reports refusal and all further actions refuse. Check reuse before argument validity. A designated invalid numeric argument on a fresh name reports a range error and changes nothing. This is an interface convention. A harness maintaining a common name environment may store it externally.

The remaining actions are `active`, `waiting`, `step(d)`, `look(w)`, `cancel(i)` and `serve(w)`. The first two return $a$ and the total live count across all lists. Stepping increases $a$ and acknowledges. Looking returns $H$. Cancellation acknowledges and deletes the named entry wherever present, even when that means no change. Service looks only if $U$ is nonempty, performs any B placement, then returns and removes the first admitted label with $q_i\le a$, or reports idle. A suppressed sample has no effect. In particular neither cancellation nor delay registration polls the wall. The complete input contract is a mathematical model.

### The equivalence relation

For each state $s$, let $f_s$ take each future word to its response word. Equal functions require equal first outputs for every action, and the successors have equal functions because every tail can follow that action. Conversely any output-preserving relation closed under common actions implies equal functions by induction. This is the usual largest congruence for deterministic response machines, as in Adámek et al., [*Well-Pointed Coalgebras*, LMCS 2013, §4.2, Lemma 4.6](https://lmcs.episciences.org/704/pdf#page=39). The stream and finite formulations agree since a stream discrepancy has a finite first position. We totalize by the refusal sink. If initial client memory agrees, the same induction couples adaptive clients through the common output history. Different past verdicts can still require different monitor states.

## A.3 · A closed description and update

Store $a,S$, used names and these ordered lists.

| List | Contents |
|---|---|
| $D$ | Labels of the admitted prefix $q_i\le a$, in queue order |
| $F$ | Remaining admitted labels and their deadlines, in queue order |
| $U$ | Unresolved labels and targets in ask-queue order |

Preserve the order within ties. Give the sink its own description. For B additionally store $J$ but discard the grouping by previous looks. For P store $z=[U\ne\varnothing\ \text{and}\ C=a]$ and a matrix with rows $D$ followed by $F$, columns $U$. A cell represents a lower set of possible projections.

$$
T_{ij}=
\begin{cases}
-\infty & q_i\le C,\\
q_i-1 & q_i>C,\ t_i<t_j,\\
q_i & q_i>C,\ t_i>t_j .
\end{cases}
$$

An empty cell $-\infty$ accepts no finite value. Tickets cannot tie. A column is needed only in the presence of an unresolved ask, so $C$ is defined whenever used.

**Comparison lemma.** At a look at coordinate $A$, if $i$ remains admitted and $j$ is reached, $j$ goes before $i$ just when $p_j=A-(H-x_j)\le T_{ij}$. Indeed $q_i\le C$ protects $i$ even at equality since clamping awards a newer ticket. For $q_i>C$ all clamped entries win. Above the clamp a tie favors $j$ precisely for $t_j<t_i$. Integer spacing turns the strict comparison into the inclusive bound $q_i-1$, still at least $C$. The reached labels retain their internal order because projection is strictly increasing in unequal targets, equal targets keep their order and the clamped prefix takes consecutive fresh tickets. This last argument uses exact arithmetic.

**Successor calculation.** The following operations use only the retained data.

1. At a look split $U$ at $H$. P merges the reached prefix into $D$ by the comparison lemma. Every reached entry is due. Set all resulting $D$ cells to empty and restrict $F$ rows to surviving asks. Now $z$ is true precisely when any survive. Even an empty reached prefix triggers the reset. B appends the prefix to $J$. Both store $H$.
2. Advancing appends the newly due prefix of $F$ to $D$ without changing cells. A strictly positive advance clears $z$. Zero preserves it.
3. A delay goes after the last equal deadline in $F$ if positive, or at the tail of $D$ if zero. Under P, existing asks all have older tickets. The new row is constant $a+d$, except that zero with $z$ true makes it empty.
4. Registering a target performs the look first. Handle an already reached target as a new zero delay. Otherwise insert after equal targets in $U$. In P put an empty cell in every $D$ row and $q_i-1$ in each $F$ row for that column. **Set $z$ true even if the look left no survivors.** No previous boundary is needed when the first column is created.
5. Cancel by deletion, including the corresponding row or column. When $U$ empties clear $z$. At service apply the conditional look. Under B concatenate $J$ after $D$, since the group receives deadline $a$ and later tickets than any admitted tie. Clear $J$. For either policy remove and report the head of $D$ if any, deleting its row in P, and otherwise return idle.
6. Answer queries from $a$ and the list lengths. Apply the input checks before any registration transition and update the used set on success only.

No old deadline or ticket discarded by this procedure needs reconstruction. The comparison lemma ensures the proposed merge is consistent. By induction, equality of descriptions is sufficient for all future responses.

## A.4 · Separating words and their exact worst-case cost

Suppose two descriptions differ within a fixed policy. Use the first applicable discrepancy below. Let $n$ count distinct live labels in the union at the starting cut. Isolate a set by cancelling all other live labels. Once maxima agree, a low sample means that common maximum, or zero against common absence. In the latter case neither side can have unresolved work.

| Discrepancy | Test and separating output |
|---|---|
| Refusal or $a$ | Read active time. |
| Used set | Try a zero delay on a name used only on one side. Only that side refuses. |
| $S$ | Look at the smaller finite maximum, or strictly below the sole finite maximum. |
| Live set | Read the count if sizes differ. Otherwise cancel a label present on one side only, then count. |
| A label ready on one side only | Isolate it. Serving low reports its label versus idle. Ready means in $D$ or $J$. |
| Future versus unresolved, or unequal future deadlines | Isolate the label. Advance to the earliest applicable deadline, then serve low. |
| Unequal unresolved targets | Isolate the label. Serve at the smaller target. |
| Inversion in the ready order, $F$ or $U$ | Isolate the inverted pair. Serve low for ready work. For $F$ first advance to the common deadline. For $U$ serve at the common target. Only numerical ties can invert in the last two cases once individual values agree. |
| B, same ready word with different split | Isolate a disputed label and register a fresh zero delay. Service low places the new label after $D$ and before $J$. |
| P, different $z$ | Isolate an unresolved $j$. Add a fresh zero delay and serve at $x_j$. The projection equals $a$. The new wait wins precisely when clamping gives $j$ a newer ticket. |
| P, unequal cell | Isolate $i,j$. Advance to their common $q_i$ for future $i$, otherwise stay at $a$. At this coordinate $A$ take the larger cut $p$ and serve at $x_j+A-p$. |

The last case always has a finite larger cut with $p\le A$, so $x_j+A-p\ge x_j>S$. This produces exactly $p$ and makes both entries eligible. Only one cut accepts $p$. Every inequality has now been separated. This proves necessity, including when some data fields are functionally redundant on a subset of states.

The direct tests take one action, or two when distinct equal-size live sets force $n\ge2$. Singleton isolation costs at most $n-1$ cancellations plus two actions. Pair isolation costs at most $n-2$ plus two. The construction uses at most one advance, one fresh wait and one service, and needs no advance together with a fresh wait. Action length ignores the sizes of numerical arguments and the costs of finding and preparing the two states.

**Lower bound.** For $n\ge1$ at zero admit $n-1$ distinctly named zero waits in the same order on each side, then the same final label with delay one versus two. The blockers must all leave before a dispatch can expose the last label. Each cancellation or service removes at most one blocker. A service that removes a blocker cannot also dispatch the last label. With no positive advance neither last wait is due. Without service all counts and queries agree, and cancelling the disputed label eliminates the only difference. In particular, inserting competitors cannot expose any queue order through a query. Hence at least $n+1$ actions are necessary. Cancel the blockers, advance one and serve. At $n=0$ two empty states with different active times require one query. This proves sharpness for both policies. Moore's [1956 finite machine bound, Theorem 6](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf#page=18) counts states. Even a single live wait can have arbitrarily many distinguishable future deadlines here.

## A.5 · What the assumptions buy

**A low look.** Suppose only the last boundary changes from $C_0$ to $C_1$, with $C_0<C_1\le a$. With fixed raw entries the only possible cell changes are from finite to empty in rows $C_0<q_i\le C_1$. Given such a row and an unresolved $j$, isolate them and serve at $x_j+a-C_0$. Projection equals $C_0$. Only the earlier boundary puts $j$ ahead. If $U$ is nonempty and $C_1=a$, a fresh zero delay gives the bit witness even with no admitted work. Forbid new registrations and the bit is unused. Even allowing strictly positive new delays and wall asks requires no bit because a new ask looks first. Without any of these discrepancies the updates prove equality. B ignores $C$ entirely.

**Integer and dense time.** At zero ask for target one with sample zero then a delay of one, or a delay of two then the same target with sample zero. Advance to two without service. The two cuts against the wall both equal one. Over exact reals store a lower interval instead, open at $q_i$ if $i$ is older than $j$, closed otherwise, or empty in a protected row. All updates use the same comparisons with this replacement. To distinguish unequal intervals choose zero against empty, a point between distinct endpoints, or the common endpoint if inclusion differs. These choices are at most $A$ in the pair test. Service at wall 1.5 in the example gives projection 1.5, splitting the histories. The sharp family survives. Rounded subtraction needs different reasoning.

**Storage.** The matrix represents linearly many label and integer slots besides the used set. Constant rows need one value. Nonconstant rows have the two values $q_i-1,q_i$. The sets of columns receiving the larger value are nested because each consists of asks older than the row ticket. Order columns by decreasing number of such sets containing them, breaking ties by $U$ order. A column in a given set has strictly larger count than any column outside it, by nesting. Store this single permutation and each nonconstant row's lower value and prefix length, together with a row kind. This encoding depends only on the description. Expansion can use quadratic scratch space. No bound on bits for unbounded values or distinction between alternative approximate encodings follows. Compatibility under tolerances can fail transitivity even when exact response equality is an equivalence.

**Finite names.** In the bounded experiment, names come from a fixed set, $S$ starts at zero, active values, delays, deadlines and targets lie in $[0,L]$ on the integer grid, and samples lie in $[0,2L]$. Overflow and reuse refuse. While a fresh label remains the tests work unchanged. A finite cut is nonnegative, so the required reaching sample is at most $2L$. When names run out, erase $z$. For B if $F$ is empty, fold $J$ into $D$. No future insertion can now separate them and subsequent committed groups follow the combined order. Normalize again after deletion or movement of the last future label. While $F$ remains, isolate a disputed ready label and a future one. Advance to the latter's deadline. It precedes $J$ but follows $D$, so the split remains observable. These rules give a closed update also at exhaustion.

| Policy at three names and $L=2$ | Reachable states | Edges | Classes | Pairs of different classes |
|---|---:|---:|---:|---:|
| P | 68,401 | 5,335,278 | 3,787 | 7,168,791 |
| B | 47,311 | 3,690,258 | 3,085 | 4,757,070 |

A raw graph search repeatedly split states by output and successor classes until stable. The comparison checked both directions of partition equality, every successor, packing and unpacking, and one witness per distinct class pair. Both partitions stabilized at depth four in this experiment. The receipt is an exhaustive check on one finite domain. The analytic conclusions above do not rely on extrapolating it. A separate internal check grouped raw states reached in at most six actions by description. In groups with multiple members, all 49 probes per member agreed on response and successor description within each group, across 184,387 transitions under P and 183,211 under B. This tests the update on the chosen inputs. It cannot establish necessity.

## A.6 · Substitution for a completed step

Fix a finite, nonempty, totally ordered set of permitted step sizes. Run each step from the same preparation. Write $w(h)$ for the first $k\ge1$ dispatch labels at completion of step $h$, keeping the entire word if shorter, even when empty. Assume a well-defined word for each input. At every attained position $i$ record its activation $d(i)=\min\{h:|w(h)|\ge i\}$ and the label at $i$ on that input. Give unattained positions activation $+\infty$ and no label.

**When does the table recover the word?** At input $h$ read the labels of the rows with $d(i)\le h$, in position order. This recovers $w(h)$ at every input if and only if

$$
h\le h' \quad\Longrightarrow\quad w(h)\text{ is a prefix of }w(h').
$$

Indeed $d(i)$ is nondecreasing in $i$ because a word exposing position $i$ exposes all earlier positions. Decoding at larger inputs can only append labels, which proves necessity. Conversely, under the prefix condition every position retains its label once attained. The length is the greatest $i$ with $d(i)\le h$, or zero if no such $i$ exists. The relation between activation inputs and length is the **inclusive** date/count inversion of Baccelli, Cohen, Olsder and Quadrat, [*Synchronization and Linearity*, web edition with October 2001 preface, §§5.5.2–3, equations (5.48)–(5.49)](https://www.rocq.inria.fr/metalau/cohen/documents/BCOQ-book.pdf#page=263), applied to step ranks. Prefix agreement supplies the persistence of each label.

**Substitution.** For two such prefix families on the same domain, table equality is equivalent to pointwise agreement of the words. Equal words at every input give the same table by construction. For the first differing row take the earlier of its two activations. At that input the labels differ or just one word has that position. At smaller inputs neither word reaches it, all earlier rows agree and no later row can be present. This gives the least distinguishing input even for simultaneous activations. To compare a deterministic verdict depending only on the word, it suffices to test the least input and all activation inputs from either table.

On two increasing inputs with $k=1$ and empty word $\varepsilon$, the word sequences $(A,\varepsilon)$, $(A,B)$ and $(A,A)$ have the same table. The first loses length and the second changes a label. Only the third is recovered. A finite check tested this criterion with $k=2$ on all 125 maps from three inputs to $\varepsilon,A,B,AB,BA$ and verified the least distinguishing input for all 171 pairs among the 19 prefix families.

**Why Proposition 3 applies.** Take a fixed finite batch with distinct labels, no failures, extra actions or callback effects. On each driver sort the requests by their step-independent first eligible coordinates $r_i$ and a fixed tie rule. If the step delivers exactly the prefix with $r_i\le L(h)$ for a nondecreasing endpoint $L$, increasing $h$ extends that prefix. Truncation at $k$ preserves the property. The crossing assumptions thus suffice. Agreement of observed words alone cannot identify the driver's mechanism.

### Applicability to the pinned drivers

Use the [deadline](../reproduction/vendor/src/deadline-clock/testing.ts) and [exact](../reproduction/vendor/src/exact-clock/testing.ts) TestClocks in this checkout. Denote them by $N$ and $E$. Use ordinary finite binary64 millisecond data, positive zero for zero, and $\mathrm{RN}$ for nearest rounding with ties to even. Require the following protocol.

1. Begin running at elapsed and wall zero. Complete an empty `advance(A)` with $A\ge0$. Without any earlier wall observation set wall once to $b$. At that instant issue a finite list of `after` and `until` calls in order with unique nonempty string labels. Negative durations become zero. Await one `advance(h)` at a representable $h$ from the closed representable interval $[l,u]$ with $0\le l\le u$. Close after observing the word.
2. No overlapping or split steps, other calls, client jobs, sleep, cancellations, reentry, suspension, resets during the batch or callback effects beyond logging. Require successful barriers and sufficient resources. The common positive safe integer step cap defaults to 10,000. Bound the label count by the smaller of this cap and $2^{31}-1$ for signed heap indexing. At most two tickets per label suffice. Require $k$ a positive safe integer.
3. For normalized $d$, keep $A+d$ and $A+u$ at most the largest finite binary64 value. Require $b+\max(A+u,\mathrm{RN}(A+u))-A<2^{1024}$. These tests are mathematical unless rounding is indicated. The wall condition avoids divergent overflow behavior.

**First keys.** Both empty advances land at $A$, which is representable. With neither a pending turn nor a timer the empty step takes no wall sample. Setting the wall changes only its anchor. The first `until` sees $b$ with no earlier maximum. During this uninterrupted step the Number active reading at elapsed $T$ is its downward binary64 projection. Thus a representable deadline $\mathrm{RN}(A+d)$ is met exactly from that elapsed coordinate onward. The exact controller has the underlying elapsed value through its registered reader and tests the exact $A+d$. A downward projection of $b+T-A$ on either side meets a representable future wall target $x$ exactly from $T=A+x-b$ onward. Saturation in the common range cannot prevent reaching any finite representable target. An immediate wall target has coordinate $A$. A crossing beyond the endpoint contributes nothing. The elapsed limit is fixed at step entry. $E$ travels exactly $h$. $N$ must cover the requested travel and reach its rounded active goal. Thus

$$
r_N(d)=\mathrm{RN}(A+d),\quad r_E(d)=A+d,\quad
r_N(x)=r_E(x)=A+\max(0,x-b)
$$

where the first two refer to durations and the last two to wall requests. The endpoints $L_N(h)=\max(A+h,\mathrm{RN}(A+h))$ and $L_E(h)=A+h$ are nondecreasing by monotonicity of addition and rounding.

**Why eligibility is enough here.** At registration all polls see the same source values. Immediate entries have deadline $A$, including a duration rounded back to $A$, and enter in registration order. The [Number controller](../reproduction/vendor/src/deadline-clock/clock.ts) and [exact controller](../reproduction/vendor/src/exact-clock/clock.ts) can request different timers. The virtual providers store the callback and recompute motion from the actual heads. An eligible head requests a turn or finds a turn pending. A turn runs before positive travel. If due work remains after dispatch there is another such turn. Otherwise any armed duration is strictly future so even an unclipped subtraction cannot rewind the exact driver. On an armed path travel stops at the first head crossing through the frozen limit, or at the limit if no such crossing exists.

At a positive-distance wall crossing only targets equal to that target are newly reached. The sampled value equals the target and their candidate projection equals the active reading. With a simultaneous new duration in $N$, the duration key is representable, so the reading must strictly exceed every earlier active reading at a look before reaching that coordinate. Thus the original ask tickets decide the common tie. In $E$ the internal reading strictly increases on positive travel. Where a wall crossing in $N$ repeats a reading, a clamped group can receive fresh tickets. No new duration can become due at that repeated value and the previous due group has drained. The new tickets preserve ask order within the tied wall group. A duration-only crossing cannot promote a later target. These cases induct over dispatches, including ties at the endpoint. At the permitted step cap no further eligible label can remain. This proves the required fixed order, including any differing registration-time polls that see the same values.

### Computation and controls

The certificate embeds finite binary64 values in integer multiples of $2^{-1074}$ ms. Fixed-point representations for binary64 sums are classical, see Neal, [*Fast Exact Summation*, arXiv:1505.05571v1, pp. 4–5](https://arxiv.org/pdf/1505.05571v1#page=5). Sort once per driver, then binary search the nonnegative encodings for each attained position. Fewer than $2^{63}$ such encodings suffice. Check the selected step and its predecessor within the domain. This bounds bisections per position by 63, without counting each comparison as a public execution. The checker evaluates a declaration. A missing action in the declaration cannot be diagnosed from it.

* At $A=1$, $b=0$ let $g=2^{-52}$, wall target $g/2$ then delay $g$. The wall crosses first at $1+g/2$, and retry at $1+g$ on both drivers. Every $h<g/2$ has both endpoints below the first crossing. At equality the rounded goal is one and requested travel reaches the wall exactly. At its successor $s=2^{-53}+2^{-105}$, $N$ reaches $1+g$, while $E$ remains below it until $h=g$. Thus the two tables in Section 6 separate only the second position. The probe receipt calls the expiration label E.
* With the same origin and anchor, ask instead for wall $g/4$ then delay $g/2$, and advance $g$. The duration rounds back to one in $N$ and fires first. $E$ serves the wall first. Changing the observer to the first winner alone cannot rescue this second declaration.
* At $A=0$ the two endpoints and every crossing agree. With $b=-g/4$, wall target one then delay one and steps through two, the first activations are one for the duration and $1+g$ for the wall. The crossing $1+g/4$ is between representable steps. Any aligned grid for this anchor has tick at most $2^{-54}$ and cannot fit the two-ms step under the $2^{53}$-tick ceiling of the adaptive grid test. This is a strict gain for the smaller observer. With $b=-3g/4$ the same label agreement holds but a callback reading elapsed time at the wall event on a step of two sees one in $N$ and $1+g$ in $E$.
* At $A=2^{53}$, $b=0$, delay one then wall two, the drivers agree on that order throughout steps two to four. Insert a wall read before setting $b$. It observes $A$ and makes wall two immediate. On a step of two the order differs, as the source challenge records. In a separate control with cap one, delay one and wall two at zero, both drivers give only the duration at step one. The checker declines this oversized batch. A rejected declaration need not imply unequal words.

The public checks compared 211 classified declarations on 1,812 step pairs, 929 equal and 883 different, each as predicted. The count of 3,626 public executions includes two further runs for the cap control. Four additional runs examined elapsed readings. This is disclosed calibration on the same code family. A finite comparison cannot prove the intervening cases or supply a population rate.
