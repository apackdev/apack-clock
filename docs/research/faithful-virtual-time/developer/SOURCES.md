# Sources for *What Your Fake Timers Aren’t Testing*

Angel J Santiago · Independent Researcher · [ORCID 0009-0002-9831-4800](https://orcid.org/0009-0002-9831-4800)

The [developer essay](what-your-fake-timers-arent-testing.html) adapts [What a Virtual Clock Must Preserve, Edition 49](evidence/edition-49.html#article). Page numbers below refer to the essay. Bracketed numbers refer to the [research bibliography](evidence/edition-49.html#article-references-and-research-record). The autosave example illustrates the same question in an editor. The request client, delivered payloads and callback logs come from controlled runs. No network request was sent.

### [Page 2](what-your-fake-timers-arent-testing.html#timeout) · [§10 · One possible order in a browser](evidence/edition-49.html#article-can-a-110-ms-reply-win-a-100-ms-timeout)

> A busy thread can delay the timer without giving the network task priority.

The paper supplies the two controlled orders, without a production scheduling claim. In the browser illustration, the response is complete at 90 ms. The same task parses the JSON and resolves a Promise with the result at 110 ms. Those durations are illustrative. The [HTML event loop](https://html.spec.whatwg.org/multipage/webappapis.html#event-loop-processing-model) selects among runnable task queues and performs microtask checkpoints. [Promise jobs](https://html.spec.whatwg.org/multipage/webappapis.html#hostenqueuepromisejob) run as microtasks. [Timers](https://html.spec.whatwg.org/multipage/timers-and-user-prompts.html#timers) and [fetch tasks](https://fetch.spec.whatwg.org/#queue-a-fetch-task) can use different task queues. The [console example](try-it.mjs) uses a bounded loop to simulate parsing. Its 100 ms timer stays armed to make the delayed callback visible. Page 2 reports individual Chrome observations with whole milliseconds rounded down. The illustrated timeline shows the idealized client, which cancels the timer if the result wins. The [separate cancellation example](turn.mjs) leaves a second timer running as a control. Neither example measures a network.

### [Page 3](what-your-fake-timers-arent-testing.html#advance) · [§10 · Delayed service](evidence/edition-49.html#article-can-a-110-ms-reply-win-a-100-ms-timeout)

> All three requests succeeded, but only two of them retried.

The [console exercise](try-it.mjs) schedules native timers and logs work starting, the result handler and the timer callback. It lets both handlers run. The original Experiment C client [2] uses two handlers and cancels the losing operation. We ran it under three schedules on all three profiles. The test supplies a value without making a network request or parsing JSON. Its `reply_delivered` event records the instant just before the test resolves the Promise for that attempt. The opening assertion asks whether the caller got the second attempt’s result. Both the first and second attempts can succeed under the original client’s rules. Our added assertion fails when the first result wins. Compare [the archived runs](evidence/request.txt), [the observations](src/timeouts.json) and [the new driver](timeout.mjs). A separate control advances directly to 110 and reproduces the punctual sequence. The separate rule on page 4 uses the age at delivery to decide whether the caller can use a result.

### [Page 4](what-your-fake-timers-arent-testing.html#rule) · [§10 · Delivery and reaction order](evidence/edition-49.html#article-can-a-110-ms-reply-win-a-100-ms-timeout)

> The result appeared first in the log. The timeout won.

The [separate reaction test](evidence/precision.txt) fulfills the sleep, then delivers the reply before either reaction. The original consumer logs the timeout from its handler. For each profile the second attempt wins, even with zero replies marked late.

### [Page 5](what-your-fake-timers-arent-testing.html#slots) · [§6 · A default clock example](evidence/edition-49.html#article-can-the-default-clock-miss-the-same-retry)

> With two chances before the check, all seven tests passed. With two chances after it, one let the retry through.

The [test](slots.mjs) checks all eight ways to take or skip three chances on each of three profiles. Only skipping all three violates the requirement to serve expiry by 2 ms. The retry is withdrawn at the end. See [archived logs](evidence/run.txt).

### [Page 7](what-your-fake-timers-arent-testing.html#finish) · [§10 · When a result is ready and when it is used](evidence/edition-49.html#article-can-a-110-ms-reply-win-a-100-ms-timeout)

> Every field matches what we got when the Promise resolved at 110 ms.

The [test driver](timeout.mjs) checks that the client returns the same four fields when the Promise resolves at 99 or 110 ms. The event log distinguishes the two runs. Compare the [original control](evidence/edition-49.html#article-can-a-110-ms-reply-win-a-100-ms-timeout) and [single-attempt example](attempt.test.mjs).

### [Page 7](what-your-fake-timers-arent-testing.html#finish) · [§3 · When a clean sweep transfers](evidence/edition-49.html#article-3-what-follows-from-a-pass)

> Once you’ve checked every schedule your test allows, the question is what could happen in the real system that your test would never let you see.

Hold inputs and the observation fixed. Assuming every virtual result passes, the missing reference results are exactly what remains to check. For an inference valid for every acceptance rule, all reference results must be covered. Compare the opposite direction in conformance [3].

### [Page 8](what-your-fake-timers-arent-testing.html#queue) · [§2 · The first letter](evidence/edition-49.html#article-2-the-first-letter)

> Your code gets zero either way. The clock learns something only if you ask.

[The controller contract](https://github.com/spankyed/apack-clock/blob/47c192152f040a6dedfd7d94dd865e4c47903510/docs/temporal-contract.md) supplies the ordering policy. The worked example isolates what the previous wall observation changes.

### [Page 9](what-your-fake-timers-arent-testing.html#schedules) · [§§2–3 · Traces and transfer](evidence/edition-49.html#article-2-the-first-letter)

> The test with the cache passes all four ways. The original runs the retry in three of them.

[Both profiles](evidence/run.txt) give the four split logs and both logs with two early wakes. The [retry test](retry.mjs) supplies the host. The shortcut belongs to this experiment.

### [Page 10](what-your-fake-timers-arent-testing.html#send) · [§12 · Companion extension](evidence/edition-49.html#article-12-should-the-request-be-sent)

> In these 16 cases per controller, caching changes some retry logs but never changes the send decision.

The research control used real reads only. The [companion script](retry.mjs) also runs the cache under the same four sample pairs and four schedules. Both versions agree on the send bit here. This is an illustration outside the scored study.

### [Page 10](what-your-fake-timers-arent-testing.html#send) · [§12 · Authorization after rollback](evidence/edition-49.html#article-12-should-the-request-be-sent)

> With the real read, each schedule gives identical public readings, callbacks and waiting counts in both rows.

The public wall maximum [1] records that expiry was observed. [Four sample pairs](evidence/authorization.txt) distinguish permanent expiry from a policy that needs the latest raw value.

### [Page 11](what-your-fake-timers-arent-testing.html#replay) · [§7 · Theorem 2](evidence/edition-49.html#article-7-how-long-can-a-test-wait)

> The least preview you need is the number of rounds earlier the helper has to decide.

Selivanov [5] and Motto Ros and Schlicht [6] give precedents for matching and binary levels. The finite count game shifts disclosure before the current decision. Each side attains both verdicts.

### [Page 12](what-your-fake-timers-arent-testing.html#three) · [§§8–9 · A five-round separation](evidence/edition-49.html#article-8-the-same-zero-three-verdicts)

> Even counting how often each set of options survives would miss the difference.

Compare simulation [7] and possible futures [8]. The example adds multiplicities. It still loses the grouping of choices. See [both strings of 32 results](evidence/run.txt). A, B and C are abstract labels in the research.

### [Page 13](what-your-fake-timers-arent-testing.html#history) · [§§4–5 · Theorem 1 and the sharp bound](evidence/edition-49.html#article-4-which-histories-may-a-clock-merge)

> If two known histories can be told apart and have n distinct live job names between them, at most n + 1 operations suffice.

Equality under continuation follows the response-function perspective of Adámek and colleagues [4]. The clock-specific result characterizes the necessary and sufficient state and bounds the actions needed to expose a difference. It assumes known histories.

### [Page 14](what-your-fake-timers-arent-testing.html#digits) · [§10 · Exact eligibility and rounded readings](evidence/edition-49.html#article-can-a-timestamp-settle-the-deadline)

> One result was ready early and the other exactly at the deadline. Every client event we recorded looked the same.

The exact profile distinguishes public numbers from internal eligibility [1]. The [three boundary checks](evidence/precision.txt) test what can be inferred from the retained trace.

### [Page 15](what-your-fake-timers-arent-testing.html#evidence) · [§11 · Comparison with exact methods](evidence/edition-49.html#article-11-could-a-simpler-method-have-done-as-well)

> Six of those 14 could fail on a schedule the program was supposed to handle.

The [commissioned challenge](evidence/edition-49.html#evidence-a-challenge-with-commissioned-applications) and the [qualifying cases](evidence/outcomes.txt) separate selected clients from qualifying families. The five mixed misses and one entirely failing reference are case counts.

### [Page 15](what-your-fake-timers-arent-testing.html#evidence) · [§11 · What must match](evidence/edition-49.html#article-what-does-the-application-need-to-match)

> To match the source of the file, the second driver needs to see a round ahead. To match a successful restore, it can always take the archive.

The [retrospective recalculation](evidence/outcomes.txt) held schedules fixed and varied the observation. A2 allows the mirror or the archive. No source was required.

### [Page 15](what-your-fake-timers-arent-testing.html#evidence) · [§11 · Predeclared comparison](evidence/edition-49.html#article-11-could-a-simpler-method-have-done-as-well)

> Our checker, direct enumeration and dynamic programming each scored 120 out of 120.

The [commissioned challenge](evidence/edition-49.html#evidence-a-challenge-with-commissioned-applications) compares three exact methods on shared inputs. The 120 judgments are dependent. The recalculation changed no registered score.

The [disclosures](evidence/edition-49.html#article-scope-record-and-assistance) apply here too. AI assisted this adaptation, including the drawings, examples and internal review. Independent human review, external replication and priority assessment remain open.
