"""Independent calendar comparators for Round 40. See README.md for guarantees.

The caller supplies a validated case and owns the resource budget. No cache,
timing setup or compiled calendar is shared across calls to assess().
"""

from bisect import bisect_left
from functools import cache


METHODS = ("punctual", "singleton", "pair", "lateness", "explicit", "dp")


def _bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


class _Client:
    """Number the instructions, merging identical suffixes."""

    def __init__(self, program):
        self.nodes = []
        self.needed = []
        intern = {}

        def build(tree):
            op = tree[0]
            if op == "stop":
                instruction = tuple(tree)
                needed = 0
            else:
                bit = 1 << tree[2]
                children = tuple(build(child) for child in tree[3:])
                instruction = (op, tree[1], bit, *children)
                needed = bit if op == "inspect" else 0
                for index in children:
                    needed |= self.needed[index]
            if instruction not in intern:
                intern[instruction] = len(self.nodes)
                self.nodes.append(instruction)
                self.needed.append(needed)
            return intern[instruction]

        self.root = build(program)

    def paths(self):
        def visit(pc, path):
            node = self.nodes[pc]
            if node[0] == "stop":
                yield node[1], path
                return
            op, t, bit, *children = node
            for answer, child in enumerate(children):
                yield from visit(child, path + [(op, t, bit, answer)])

        yield from visit(self.root, [])


class _Side:
    """Poll once per epoch. Deleting a ticket cannot reorder two surviving ones."""

    def __init__(self, client, jobs, side):
        self.client = client
        self.horizon = len(side["tape"])
        self.slots = side["slots"]
        self.rule = side["rule"]
        self.delay = side["delay"]
        self.capacity = [0] * (self.horizon + 1)
        self.expire = [0] * (self.horizon + 1)
        self.check = [0] * (self.horizon + 1)
        self.queues = [()]
        self.release = {}
        self.cut = {}
        due = {}
        pending = []
        for epoch in self.slots:
            self.capacity[epoch] += 1
        for i, (kind, value, end) in enumerate(jobs):
            bit = 1 << i
            self.cut[bit] = min(end, self.horizon)
            self.expire[self.cut[bit]] |= bit
            if kind == "after":
                due[bit] = (value, i)
            else:
                pending.append((value, i))
        live = ((1 << len(jobs)) - 1) & ~self.expire[0]
        self.start = (live, 0, 0, client.root)
        pending.sort(reverse=True)
        fresh = len(jobs)
        previous = high = 0
        for t, (active, wall) in enumerate(side["tape"], 1):
            high = max(high, wall)
            while pending and pending[-1][0] <= high:
                target, i = pending.pop()
                projected = active - (high - target)
                if projected <= previous:
                    due[1 << i] = (previous, fresh)
                    fresh += 1
                else:
                    due[1 << i] = (projected, i)
            previous = active
            queue = [b for b in due if due[b][0] <= active]
            queue.sort(key=due.__getitem__)
            self.queues.append(queue)
            for bit in queue:
                if bit not in self.release:
                    self.release[bit] = t
                    deadline = t + self.delay
                    if self.rule != "optional" and deadline <= self.cut[bit]:
                        self.check[deadline] |= bit

    def prefixes(self, t, live):
        # A count fixes the effects of all slots at this epoch.
        result = [0]
        for bit in self.queues[t]:
            if len(result) > self.capacity[t]:
                break
            if live & bit:
                result.append(result[-1] | bit)
        return result

    def advance(self, t, state, batch):
        live, done, last, pc = state
        if batch:
            live &= ~batch
            done |= batch
            last = t
        # An already dispatched job has also answered its own F window.
        if live & self.check[t] and (self.rule == "P" or last < t - self.delay):
            return None
        node = self.client.nodes[pc]
        while node[0] != "stop" and node[1] == t:
            if node[0] == "withdraw":
                live &= ~node[2]
                pc = node[3]
            else:
                pc = node[4] if done & node[2] else node[3]
            node = self.client.nodes[pc]
        if self.rule != "F" or last < t + 1 - self.delay:
            last = 0
        return live & ~self.expire[t], done, last, pc

    def verdict(self, state):
        return self.client.nodes[state[3]][1]


def _run(side, mask, counts=None):
    state = side.start
    for t in range(1, side.horizon + 1):
        n = side.capacity[t]
        used = (mask & ((1 << n) - 1)).bit_count()
        mask >>= n
        choices = side.prefixes(t, state[0])
        actual = min(used, len(choices) - 1)
        state = side.advance(t, state, choices[actual])
        if state is None:
            return None
        if counts is not None:
            counts.append(actual)
    return side.verdict(state)


def _explicit(side, game):
    outcomes = set()
    tree = {}
    for mask in range(1 << len(side.slots)):
        counts = [] if game else None
        result = _run(side, mask, counts)
        if result is not None:
            outcomes.add(result)
            if game:
                cursor = tree
                for count in counts:
                    cursor = cursor.setdefault(count, {})
                cursor[None] = result
    return outcomes, tree


def _trie_game(left, right):
    if None in left:
        return left[None] == right[None]
    return all(any(_trie_game(a, b) for b in right.values()) for a in left.values())


def _forward(side, game):
    frontier = {side.start}
    layers = []
    for t in range(1, side.horizon + 1):
        successors = set()
        edges = {}
        for state in frontier:
            row = []
            for batch in side.prefixes(t, state[0]):
                child = side.advance(t, state, batch)
                if child is not None:
                    live, done, last, pc = child
                    key = (live, done & side.client.needed[pc], last, pc)
                    successors.add(key)
                    if game:
                        row.append(key)
            if game:
                edges[state] = row
        frontier = successors
        if game:
            layers.append(edges)
        if not frontier:
            return set(), []
    outcomes = {side.verdict(state) for state in frontier}
    if game:
        # Remove disclosures that cannot occur on any legal completed play.
        viable = frontier
        for edges in reversed(layers):
            for key in list(edges):
                allowed = tuple(x for x in edges[key] if x in viable)
                if allowed:
                    edges[key] = allowed
                else:
                    del edges[key]
            viable = edges
    return outcomes, layers


def _state_game(left, right, ref, vir):
    @cache
    def win(t, a, b):
        if t == len(left):
            return ref.verdict(a) == vir.verdict(b)
        return all(any(win(t + 1, x, y) for y in right[t][b]) for x in left[t][a])

    return win(0, ref.start, vir.start)


def _projection(side, pairs):
    """Upper bound and sets of outcomes that must each contain a real outcome."""
    # Adjacent positions are opposite answers. Position zero is always true.
    question = {}
    at = [[] for _ in range(side.horizon + 1)]
    for node in side.client.nodes:
        if node[0] == "inspect":
            key = node[1], node[2]
            if key not in question:
                no = 1 << (2 * len(question) + 1)
                question[key] = no
                at[node[1]].append((node[2], no))

    seen = 0
    joint = {}

    def observe(t, state, row):
        nonlocal seen
        if t > side.horizon:
            seen |= row
            if pairs:
                for literal in _bits(row):
                    joint[literal] = joint.get(literal, 0) | row
            return
        for batch in side.prefixes(t, state[0]):
            child = side.advance(t, state, batch)
            if child is not None:
                observed = row
                for bit, no in at[t]:
                    observed |= no << 1 if child[1] & bit else no
                observe(t + 1, child, observed)

    observe(1, side.start, 1)
    if not seen:
        return set(), set()
    upper = set()
    possible = {}
    for verdict, path in side.client.paths():
        required = opposite = 0
        for op, t, bit, answer in path:
            if op == "inspect":
                no = question[t, bit]
                required |= no << answer
                opposite |= no << (1 - answer)
        compatible = seen & ~opposite
        if pairs:
            for literal in _bits(required):
                compatible &= joint.get(literal, 0)
        if required & ~compatible:
            continue
        upper.add(verdict)
        # Every observed tuple had at least one run. Which verdicts could
        # explain it? Never read the real verdict back from that run.
        for a in _bits(compatible):
            partners = compatible & joint[a] & (a - 1) if pairs else 0
            possible.setdefault((a,), set()).add(verdict)
            for b in _bits(partners):
                possible.setdefault((a, b), set()).add(verdict)
    return upper, {frozenset(values) for values in possible.values()}


def _lateness(side):
    # These two probes give concrete evidence including non-emptiness.
    witnessed = {_run(side, -1), _run(side, 0)} - {None}
    if not witnessed:
        return set(), set()
    slots = sorted(side.slots)
    upper = set()
    for verdict, path in side.client.paths():
        cut = side.cut.copy()
        first = side.release.copy()
        yes = {}
        for op, t, bit, answer in path:
            if op == "withdraw":
                cut[bit] = min(cut[bit], t)
            elif answer:
                yes[bit] = min(t, yes.get(bit, t))
            else:
                first[bit] = max(t + 1, first.get(bit, side.horizon + 1))
        # Test one job at a time, relaxing priority and resource contention.
        attainable = set()
        windows = []
        for bit, end in cut.items():
            low = first.get(bit, side.horizon + 1)
            high = min(end, yes.get(bit, end))
            release = side.release.get(bit, side.horizon + 1)
            deadline = release + side.delay
            mandatory = side.rule == "P" and deadline <= end
            if mandatory:
                high = min(high, deadline)
            if side.rule == "F" and deadline <= end:
                windows.append((release, deadline))
            start = bisect_left(slots, low)
            if start == len(slots) or slots[start] > high:
                if mandatory or bit in yes:
                    break
            elif side.rule == "F":
                attainable.update(t for t in slots[start:] if t <= high)
        else:
            if all(any(a <= t <= b for t in attainable) for a, b in windows):
                upper.add(verdict)
    return upper, {frozenset([v]) for v in witnessed}


def _bounds(method, side):
    if method == "lateness":
        return _lateness(side)
    return _projection(side, method == "pair")


def _decision(yes):
    return "certified" if yes else "refuted"


def assess(case, method):
    """Give one prediction. Only 'punctual' uses the status names heuristically."""
    question = case.get("question")
    game = question == "causal"
    if (case.get("mode") != "calendar" or method not in METHODS
            or question not in ("safety", "coverage", "causal")
            or (game and method not in ("explicit", "dp"))):
        return "unresolved"
    client = _Client(case["program"])
    ref = _Side(client, case["jobs"], case["reference"])
    safety = question == "safety"
    accepted = set(case["allow"])
    virtual = case.get("virtual")
    if method == "punctual":
        reference_run = _run(ref, -1)
        if reference_run is None:
            return "unresolved"
        if safety and not (virtual and virtual["rule"] == "P" and virtual["delay"] == 0):
            return _decision(reference_run in accepted)
        virtual_run = _run(_Side(client, case["jobs"], virtual), -1)
        if safety:
            tested = reference_run if virtual_run is None else virtual_run
            return _decision(tested in accepted)
        if virtual_run is None:
            return "unresolved"
        return _decision(reference_run == virtual_run)

    if method in ("singleton", "pair", "lateness"):
        upper, required = _bounds(method, ref)
        if not upper:
            return "unresolved"
        if safety:
            allowed = guaranteed = accepted
        else:
            vir = _Side(client, case["jobs"], virtual)
            allowed, needed = _bounds(method, vir)
            if not allowed:
                return "unresolved"
            guaranteed = {v for group in needed if len(group) == 1 for v in group}
        if upper <= guaranteed:
            return "certified"
        if any(group.isdisjoint(allowed) for group in required):
            return "refuted"
        return "unresolved"

    solve = _explicit if method == "explicit" else _forward
    source, left = solve(ref, game)
    if not source:
        return "unresolved"
    if safety:
        return _decision(source <= accepted)
    vir = _Side(client, case["jobs"], virtual)
    target, right = solve(vir, game)
    if not target:
        return "unresolved"
    if not source <= target:
        return "refuted"
    if not game:
        return "certified"
    if method == "explicit":
        return _decision(_trie_game(left, right))
    return _decision(_state_game(left, right, ref, vir))
