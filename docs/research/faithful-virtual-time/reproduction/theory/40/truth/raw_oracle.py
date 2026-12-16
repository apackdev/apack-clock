"""Exhaustive calendar oracle. Inputs are well-formed finite JSON values."""


def execute(case, sideName, mask):
    """Replay one raw slot mask. Return None exactly when a promise fails."""
    side = case[sideName]
    jobs = case["jobs"]
    client = case["program"]
    live = set(range(len(jobs)))
    end = [cutoff for _, _, cutoff in jobs]
    priority = {i: (value, i) for i, (method, value, _) in enumerate(jobs)
                if method == "after"}
    next_ticket = len(jobs)
    previous_active = high_wall = slot = 0
    release = {}
    delivered = {}
    deliveries, answers, waiting = [], [], []

    for t, (active, wall) in enumerate(side["tape"], 1):
        # Poll even on epochs with no service. A promoted deadline keeps its key.
        high_wall = max(high_wall, wall)
        crossed = sorted((jobs[i][1], i) for i in live
                         if i not in priority and jobs[i][1] <= high_wall)
        for target, i in crossed:
            projected = active - (high_wall - target)
            if projected <= previous_active:
                priority[i] = (previous_active, next_ticket)
                next_ticket += 1
            else:
                priority[i] = (projected, i)
        previous_active = active
        for i in live:
            if i in priority and priority[i][0] <= active:
                release.setdefault(i, t)

        # Consume one bit per opportunity, including skips and empty polls.
        dispatches = []
        for _ in range(side["slots"].count(t)):
            selected = mask & (1 << slot)
            slot += 1
            if selected:
                first = min((i for i in live if i in release),
                            key=priority.__getitem__, default=None)
                if first is not None:
                    live.remove(first)
                    delivered[first] = t
                    dispatches.append(first)
        deliveries.append(dispatches)

        bits = []
        while client[0] != "stop" and client[1] == t:
            label = client[2]
            if client[0] == "inspect":
                bit = int(label in delivered)
                bits.append(bit)
                client = client[3 + bit]
            else:  # withdraw
                if label in live:
                    live.remove(label)
                    end[label] = t
                client = client[3]
        answers.append(bits)
        for i, cutoff in enumerate(end):
            if cutoff == t:
                live.discard(i)
        waiting.append(len(live))

    # Test obligations against the completed history, even after a client stop.
    for i, start in release.items():
        deadline = start + side["delay"]
        if deadline > end[i]:
            continue
        if side["rule"] == "P":
            if i not in delivered or delivered[i] > deadline:
                return None
        if side["rule"] == "F":
            if not any(start <= t <= deadline for t in delivered.values()):
                return None

    return {"verdict": client[1], "counts": [len(row) for row in deliveries],
            "deliveries": deliveries, "answers": answers,
            "waiting": waiting, "mask": mask}


def enumerate_runs(case, sideName):
    """Retain distinct masks even if they generate the same callbacks."""
    for mask in range(1 << len(case[sideName]["slots"])):
        run = execute(case, sideName, mask)
        if run is not None:
            yield run


def _by_count(runs, index):
    groups = {}
    for run in runs:
        groups.setdefault(run["counts"][index], []).append(run)
    return groups.values()


def _can_reply(reference, virtual, index):
    # Both arguments contain all legal completions of the disclosures so far.
    if index == len(reference[0]["counts"]):
        # Each count word fixes the callbacks, client path and verdict on its side.
        return reference[0]["verdict"] == virtual[0]["verdict"]
    replies = _by_count(virtual, index)
    return all(any(_can_reply(r, v, index + 1) for v in replies)
               for r in _by_count(reference, index))


def judge(case):
    """Decide a safety, coverage or causal query over legal histories."""
    reference = list(enumerate_runs(case, "reference"))
    if not reference:
        return "unresolved"
    if case["question"] == "safety":
        holds = all(r["verdict"] in case["allow"] for r in reference)
    else:
        virtual = list(enumerate_runs(case, "virtual"))
        if not virtual:
            return "unresolved"
        if case["question"] == "coverage":
            holds = {r["verdict"] for r in reference} <= {v["verdict"] for v in virtual}
        else:
            holds = _can_reply(reference, virtual, 0)
    return "certified" if holds else "refuted"
