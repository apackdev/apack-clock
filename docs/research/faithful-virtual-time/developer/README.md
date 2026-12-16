# What Your Fake Timers Aren’t Testing

Angel J Santiago · Independent Researcher · [ORCID 0009-0002-9831-4800](https://orcid.org/0009-0002-9831-4800)

[Read offline](what-your-fake-timers-arent-testing.html) · [Illustrated PDF](output/pdf/what-your-fake-timers-arent-testing.pdf) · [Source key](SOURCES.md) · [Research extracts](evidence/edition-49.html)

**For a reading list**  
Your JavaScript client starts a 100 ms timer. The download takes 90 ms and parsing takes another 20. Will the client retry?

## Reading

The first seven pages follow a request through a timeout, a retry and a decision about whether to use the result. The client starts its timer when it sends the request and waits for the parsed value. The browser example illustrates one way the value can be ready at 110 ms even though all the bytes were in by 90 ms. The test skips the network and the parser. It resolves a Promise at 110 ms with a stand-in value, `payload-1`.

In “Try it yourself,” choose **90 ms** or **110 ms**. Each button starts a new run in your browser. It schedules a 100 ms timer and asks the browser to begin work at the selected time. A loop simulates synchronous parsing until 110 ms have elapsed. The exercise leaves the timer running so you can see which callback ran first.

The next section shows two runs we observed in Chrome. Later examples follow a retry and an autosave bug. The eight pages of further reading cover a cached clock read, live replay, clock memory, rounding and the study of 24 programs.

Open the HTML directly from disk. It embeds the illustrations, controls and recorded observations. All explanations stay visible as you read, even with JavaScript turned off. Each of the ten activities works with Tab, Enter or Space. To hide the activities, open Contents and choose “Read without exercises”.

The PDF and browser printout include all answers. For browser printing, choose portrait at 100% on A4 or US Letter with background graphics on and browser headers and footers off. The supplied PDF uses US Letter.

## Try it with Node

From this directory, run the four small examples without installing any packages. Use Node 24.16 or later.

~~~sh
node try-it.mjs
node turn.mjs
node --test attempt.test.mjs autosave.mjs
~~~

[The console exercise](try-it.mjs) is self-contained. Run it as written for the 90 ms case. Once all three lines have printed, call `demo(110)` in the same browser console or change the last line of the file and run it again. The optional second argument defaults to `console.log`. The HTML reader passes its own output function. The only globals needed are the built-in `console`, `performance`, `Math`, `setTimeout` and `Promise`.

The log shows elapsed milliseconds rounded down. Compare line order if readings tie. The 90 ms case deliberately occupies the main thread for about 20 ms. The loop stops after ten million iterations as a precaution. Use real timers in a foreground tab. If work starts at or after 100 ms, the run missed the intended overlap. The exercise measures local scheduling and simulates parsing. It sends no request and makes no retry.

[The native timer example](turn.mjs) runs separately from the article. The script sets two timers for 100 ms and asks to start processing the response at 90 ms. It keeps one JavaScript turn busy until at least 110 ms to stand in for synchronous parsing. The processing code resolves the reply Promise. Its handler cancels one timer, and the other timer lets you see when the callback gets to run. Read the events in order even if two reported times round to the same number.

This is an illustration using native timers with no network or client package. If the host misses the requested start window, the script tries once more starting the work immediately. It checks the actual times and event order. The browser checks run the same module in Chrome. Opening the article itself never starts a busy loop.

[The single-request example](attempt.test.mjs) isolates a single attempt. Move the clock, deliver a reply and wake a timeout in different orders. It uses two manually resolved Promises and omits the coordinator’s retries and cancellation logic. [The autosave example](autosave.mjs) calls the debounce handler by hand. Remove the revision check in a working copy and compare failures after the first and second replies. Neither example contacts a server.

## Reproduce the article’s client and retry logs

Use [the offline checker](check-package.py) with a local Git checkout of [apack-clock](https://github.com/spankyed/apack-clock/tree/47c192152f040a6dedfd7d94dd865e4c47903510) containing revision `47c192152f040a6dedfd7d94dd865e4c47903510` and its TypeScript and Node type dependencies already installed. The checker exports that revision to a temporary directory, builds the package and supplies the unmodified Experiment C client. The checkout and its build output are left untouched. The checked run used Node 24.16.0, TypeScript 5.9.3, npm, Python and Git.

~~~sh
repo=/path/to/apack-clock
python3 -B check-package.py --repo "$repo"
python3 -B check-package.py --repo "$repo" --timeout-json | diff -u src/timeouts.json -
python3 -B check-package.py --repo "$repo" --json | diff -u src/observations.json -
~~~

- [The request driver](timeout.mjs) uses the package’s standard test driver for the punctual case and a supplied host for both delayed cases. Run it through the checker, which supplies `consumer.ts` and the package. Each opening schedule must agree on all three profiles. The script checks `assert.equal(result.attempt, 2)` inside `expectRetry` and verifies the expected assertion failure when the result handler wins. The program reports the winning attempt and time from that attempt’s start to delivery. A separate check rejects values that took 100 active milliseconds or more to become available. One additional run advances straight to 110. Another delivers at 99 and moves to 110 in the same JavaScript turn. The test records both times.
- [The cancellation test](slots.mjs) checks what happens when one chance to run a callback moves past the cancellation check. It compares all three profiles with the [recorded output](evidence/run.txt).
- [The retry test](retry.mjs) uses the deadline and experimental exact profiles. The two digits mark chances to run work, left to right. A 1 offers a wake. The slash is the cancellation check. A hyphen on the console or a dot in the article means no delivery. “Early” puts both chances before the check. The send table uses the real read. The companion also asserts agreement with the cache on those 16 decisions per profile.
- The first exercise measures native timers on demand. The retry timeline uses [recorded requests](src/timeouts.json), and later exercises use [callback logs](src/observations.json). The three-answer exercise plays against your choices and reuses the resulting input when you try one round of preview.

## Edit and rebuild

Edit [the shared article and ten vector drawings](src/story.html). Each section starts a print page. The `data-note` spans supply exact quotations in [the source key](SOURCES.md). [Source notes](src/notes.json) identify the arguments and evidence. [Styles](src/type.css) and [the interactive controls](src/reader.js) are separate. Both editions use the same text and diagrams. The build embeds the function in [try-it.mjs](try-it.mjs) for the interactive exercise. Update that file and the printed listing together.

Run these commands from the directory containing this README. The first requires only Python 3.10+ and regenerates the self-contained HTML and source key.

~~~sh
python3 -B build.py
~~~

The full build also uses Chrome, Node with Playwright, and Python with ReportLab and pypdf. The layout was checked on macOS with Georgia, Helvetica Neue and Menlo, Playwright 1.65.1, ReportLab 4.4.10 and pypdf 6.21.4. Font substitution can change line breaks. The PDF build stops if the count changes. Set `NODE_PATH` to a directory containing the Playwright module and `BROWSER_PATH` to the Chrome executable, or omit both when Playwright resolves locally and its bundled Chromium is installed. Use Poppler for verification.

~~~sh
export NODE_PATH=/path/to/node_modules
export BROWSER_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
proofs=$(mktemp -d)
python3 -B build.py --checks --keep "$proofs"
python3 -B verify.py --proofs "$proofs"
~~~

Use `--print` to export just the PDF. Use `python3 -B verify.py` to check the supplied files with Node, Python and Poppler. The [browser tests](src/tests.cjs) cover the controls and alternate print states. The [content checks](verify.py) cover source quotes, local links, code, logs, arithmetic and comparisons. The supporting extracts retain the original article and evidence text. Links to material outside the selection were removed from that local copy.

To verify the package as received, run `shasum -a 256 -c SHA256SUMS` before rebuilding. Exporting a PDF again can change internal metadata.

## Scope and credits

This editorial companion adapts *What a Virtual Clock Must Preserve*, research edition 49. The opening result comes from a controlled run of the report’s client. The network is simulated. Autosave is an illustrative example. The original study scores and research files are unchanged. AI assisted with the research, adaptation, drawings, code and internal reviews. Reviewers shared a model family and workspace access. Independent human assessment, historical priority and external replication remain open.
