"""Replay the 24 V1 clients from their finite calendars. Python 3.9+, offline."""

from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = [area + str(i) for area in "ABCD" for i in range(1, 7)]
SIDES = ("reference", "punctual", "alternative")
QUESTIONS = (("punctual", "safety"), ("punctual", "coverage"), ("punctual", "causal"),
             ("alternative", "coverage"), ("alternative", "causal"))
# SHA-256 commitments from the forecast and examination records. The prediction
# digest is metadata in the judgment file. No prediction is used to decide a case.
QUERIES = "69aa11705dd126d92a49c736bf502d23577b9461d67298b854d28ea05d09cef5"
PREDICTIONS = "733aa23d3589c0990829afc8305cf817126a96a439ef3f0a87222f2b70ab9111"
JUDGMENTS = "c63aef0613bfdca98f86b0678d663da6dc566046ab1f26cd7fcaf89b2f7a6e61"
QUALIFIERS = "5e424ebb247244fef33237c0f28602449b7fcd8a1ecf5737fb3cbf6abef2d41d"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def encode(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")


def read_inputs():
    cases = json.loads((HERE / "clients.json").read_bytes())
    archive = json.loads((HERE / "archive.json").read_bytes())
    check(set(cases) == set(archive) == set(NAMES), "Expected A1 through D6")
    queries = []
    for name in NAMES:
        c = cases[name]
        ids = archive[name]["queries"]
        check(len(ids) == 5, name + " needs five query IDs")
        for key, (side, question) in zip(ids, QUESTIONS):
            case = dict(mode="calendar", jobs=c["jobs"], program=c["program"], allow=c["allow"],
                        question=question, reference=c["reference"], virtual=c[side])
            queries.append(dict(id=key, case=case))
    queries.sort(key=lambda r: r["id"])
    flags = [archive[n]["qualifies"] for n in NAMES]
    check(sha256(encode(queries)).hexdigest() == QUERIES, "Query digest mismatch")
    check(sha256(encode(flags)).hexdigest() == QUALIFIERS, "Qualification digest mismatch")
    return cases, archive


def execute(case, side, mask):
    """Run through the full horizon even when the client has already decided."""
    jobs, node = case["jobs"], case["program"]
    cutoff = [job[2] for job in jobs]
    live = set(range(len(jobs)))
    priority = {i: (x, i) for i, (kind, x, _) in enumerate(jobs) if kind == "after"}
    ticket = len(jobs)
    previous = maximum = slot = 0
    due, served = {}, {}
    deliveries, answers, waiting = [], [], []
    for t, (active, wall) in enumerate(side["tape"], 1):
        maximum = max(maximum, wall)
        # Promote each crossed wall target exactly once, in target and ticket order.
        crossed = sorted((jobs[i][1], i) for i in live - priority.keys() if jobs[i][1] <= maximum)
        for target, i in crossed:
            projected = active - (maximum - target)
            if projected <= previous:
                priority[i] = previous, ticket
                ticket += 1
            else:
                priority[i] = projected, i
        previous = active
        for i in live & priority.keys():
            if priority[i][0] <= active:
                due.setdefault(i, t)

        deliveries.append([])
        for _ in range(side["slots"].count(t)):
            ready = live & due.keys()
            if mask & (1 << slot) and ready:
                i = min(ready, key=priority.__getitem__)
                live.remove(i)
                served[i] = t
                deliveries[-1].append(i)
            slot += 1

        answers.append([])
        while node[0] != "stop" and node[1] == t:
            op, _, i, *branches = node
            if op == "inspect":
                answer = int(i in served)
                answers[-1].append(answer)
                node = branches[answer]
            else:
                check(op == "withdraw", "Unexpected program node")
                if i in live:
                    live.remove(i)
                    cutoff[i] = t
                node = branches[0]
        live = {i for i in live if cutoff[i] > t}
        waiting.append(len(live))

    check(node[0] == "stop" and slot == len(side["slots"]), "Incomplete execution")
    legal = True
    for i, start in due.items():
        end = start + side["delay"]
        if end > cutoff[i]:
            continue
        if side["rule"] == "P":
            legal &= i in served and served[i] <= end
        elif side["rule"] == "F":
            legal &= any(start <= t <= end for t in served.values())
        else:
            check(side["rule"] == "optional", "Unexpected service rule")
    return legal, dict(mask=mask, verdict=node[1], counts=list(map(len, deliveries)),
                       deliveries=deliveries, answers=answers, waiting=waiting)


def enumerate_side(case, side):
    """Hash all legal masks before merging equal count words for the game."""
    digest = sha256()
    words, first = {}, {}
    count = 0
    for mask in range(1 << len(side["slots"])):
        legal, run = execute(case, side, mask)
        if legal:
            count += 1
            digest.update(encode(run))
            word, label = tuple(run["counts"]), run["verdict"]
            check(words.setdefault(word, label) == label, "Ambiguous count word")
            first.setdefault(label, mask)
    check(count, "Infeasible calendar")
    return words, dict(count=count, masks=first, digest=digest.hexdigest())


def preview(h, v):
    """Least lookahead in epochs, or None when a reference outcome is absent."""
    if not set(h.values()) <= set(v.values()):
        return None
    horizon = len(next(iter(h)))
    finals = {(a, b) for a in h for b in v if h[a] == v[b]}
    for lag in range(horizon):
        wins = finals
        for t in range(horizon, 0, -1):
            # At reply t the reference has disclosed through min(horizon, t+lag).
            # A previous pair wins iff every such disclosure has a winning reply.
            old = min(horizon, t - 1 + lag) if t > 1 else 0
            required, possible = defaultdict(set), defaultdict(set)
            for a in h:
                required[a[:old]].add(a[:t + lag])
            for a, b in wins:
                possible[a[:old], b[:-1]].add(a)
            wins = {p for p in possible if possible[p] == required[p[0]]}
        if ((), ()) in wins:
            return lag
    raise ValueError("Full disclosure did not suffice after coverage")


def binary_preview(h, v, allowed):
    """Independently check the pass-bit game by the last split formula."""
    def split(table):
        return max(next(i for i, (x, y) in enumerate(zip(a, b), 1) if x != y)
                   for a in table for b in table if table[a] != table[b])

    h, v = ({w: x in allowed for w, x in table.items()} for table in (h, v))
    lag = preview(h, v)
    expected = None
    if set(h.values()) <= set(v.values()):
        expected = 0 if len(set(h.values())) == 1 else max(0, split(h) - split(v))
    check(lag == expected, "Binary split discrepancy")
    return lag


def d5_control(case):
    """Delete the second withdrawal, then perturb just one wall sample."""
    variant = deepcopy(case)
    branch = variant["program"][3]
    check(branch[4][:3] == ["withdraw", 3, 0], "D5 withdrawal missing")
    branch[4] = branch[4][3]

    def outcome(c, side, mask):
        ok, run = execute(c, side, mask)
        return ok, run["deliveries"], run["verdict"]

    total = 0
    for side in SIDES:
        for mask in range(1 << len(case[side]["slots"])):
            check(outcome(case, case[side], mask) == outcome(variant, case[side], mask),
                  "D5 withdrawal changed an original outcome")
            total += 1
    changed = deepcopy(case["reference"])
    changed["tape"][2][1] = 1
    pair = [outcome(c, changed, 7) for c in (case, variant)]
    check(pair == [(True, [[], [], [1], []], "FILLER"),
                   (True, [[], [], [1], [0]], "OVERLAP")], "D5 control mismatch")
    print("D5 withdrawal control:", total, "masks unchanged, changed wall gives",
          pair[0][-1], "vs", pair[1][-1])


def main():
    cases, archive = read_inputs()
    legal, rows, attempted = Counter(), [], 0
    passing, mixed, forbidden, qualifying = set(), set(), set(), set()
    named, coarse = {}, {}
    print("ID  Qualifies  Answers  Punctual pass  Alternative preview (name, bit)")
    for name in NAMES:
        c, key = cases[name], archive[name]
        words, summaries = {}, {}
        for side in SIDES:
            words[side], summaries[side] = enumerate_side(c, c[side])
            attempted += 1 << len(c[side]["slots"])
            legal[side] += summaries[side]["count"]
        h, p, a = (words[side] for side in SIDES)
        H, P, allowed = set(h.values()), set(p.values()), set(c["allow"])
        check(len(P) == 1, name + " lacks a unique punctual verdict")
        if key["qualifies"]:
            qualifying.add(name)
        if P <= allowed:
            passing.add(name)
            if H - allowed:
                (mixed if H & allowed else forbidden).add(name)

        for side in ("punctual", "alternative"):
            named[name, side] = preview(h, words[side])
            coarse[name, side] = binary_preview(h, words[side], allowed)
        gap, bit = named[name, "alternative"], coarse[name, "alternative"]
        if gap:
            check(H <= allowed and bit == 0, name + " positive preview pass-bit mismatch")
            check(all(binary_preview(h, a, {label}) == gap for label in H),
                  name + " singleton control mismatch")
        answers = ""
        for query, (side, question) in zip(key["queries"], QUESTIONS):
            lag = named[name, side]
            yes = {"safety": H <= allowed, "coverage": lag is not None, "causal": lag == 0}[question]
            answers += "Y" if yes else "N"
            truth = dict(status="certified" if yes else "refuted",
                         reference=summaries["reference"], virtual=summaries[side])
            rows.append(dict(id=query, truth=truth))
        check(answers == key["answers"], name + " judgment mismatch")
        print(f"{name}  {str(name in qualifying):9}  {answers}    {str(name in passing):13}  {gap}, {bit}")

    rows.sort(key=lambda r: r["id"])
    record = dict(inputs=QUERIES, predictions=PREDICTIONS, rows=rows)
    check(sha256(encode(record)).hexdigest() == JUDGMENTS, "Judgment digest mismatch")
    covered = {n for n in NAMES if named[n, "alternative"] is not None}
    positive = {n: named[n, "alternative"] for n in NAMES if named[n, "alternative"]}
    bit_covered = {n for n in NAMES if coarse[n, "alternative"] is not None}
    check(positive == {"A2": 1, "B2": 2, "C2": 3, "D2": 1}, "Named preview mismatch")
    check(bit_covered == covered | {"C3"} and len(bit_covered) == 21
          and all(coarse[n, "alternative"] == 0 for n in bit_covered), "Pass-bit mismatch")
    print("\nMatched all", len(rows), "archived judgments and all three SHA-256 commitments.")
    print(f"Masks: {attempted} total, {sum(legal.values())} legal", dict(legal))
    all_names = set(NAMES)
    assigned = {n for n in NAMES if int(n[1]) <= 4}
    misses = mixed | forbidden
    print("\nGroup       Clients  Punctual passes  Unsafe among passes")
    for label, group in (("Assigned", assigned), ("Open", all_names - assigned),
                         ("Pooled", all_names), ("Qualifying", qualifying)):
        print(f"{label:10}  {len(group):7}  {len(group & passing):15}  {len(group & misses):19}")
    print("Qualifying misses, mixed:", *sorted(qualifying & mixed))
    print("Qualifying misses, always failing:", *sorted(qualifying & forbidden))
    print("Qualifying service rules:", dict(Counter(cases[n]["reference"]["rule"]
                                                    for n in sorted(qualifying))))
    print("\nDriver       Observation  Uncovered  Needs preview  Immediate")
    for side in ("punctual", "alternative"):
        for label, costs in (("name", named), ("pass bit", coarse)):
            values = [costs[n, side] for n in NAMES]
            print(f"{side:11}  {label:11}  {values.count(None):9}  "
                  f"{sum(map(bool, values)):13}  {values.count(0):9}")
    print("Named alternative preview in epochs:", positive)
    print("Qualifying covered alternatives needing preview:",
          len(qualifying & positive.keys()), "of", len(qualifying & covered))
    d5_control(cases["D5"])


if __name__ == "__main__":
    main()
