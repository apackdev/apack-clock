"""Finite checks for What a Virtual Clock Must Preserve. See README.md."""

from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product


def check(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label} got {actual!r}, expected {expected!r}")


# Supplement D. Label 0 denotes the duration. A wall's target is its label.
def dispatch_rank(active, deadline, order, wall):
    """At the first look, sort admitted jobs and count those preceding 0."""
    queue = [(deadline, order.index(0), 0)]
    for target in sorted(order):
        if 0 < target <= wall:
            projected = active - (wall - target)
            # Clamped jobs get fresh tickets in target order.
            ticket = len(order) + target if projected <= 0 else order.index(target)
            queue.append((max(0, projected), ticket, target))
    return [label for _, _, label in sorted(queue)].index(0)


def rank_table(active, targets):
    """One row per distinct response pattern, one column per offset."""
    offsets = range(targets[0], targets[-1] + active)
    rows = set()
    for order in permutations((0,) + targets):
        for q in range(1, active + 1):
            row = tuple(dispatch_rank(active, q, order, y) for y in offsets)
            thresholds = [q if order.index(x) < order.index(0) else q - 1
                          for x in targets]
            predicted = tuple(sum(t >= active + x - y
                                  for t, x in zip(thresholds, targets))
                              for y in offsets)
            check("D1 rank", row, predicted)
            rows.add(row)
    return sorted(rows)


def costs(rows):
    # A pair differing in just one column forces that test for both rows.
    # Grouping by all other columns finds every such pair.
    columns = range(len(rows[0]))
    required = [set() for row in rows]
    partitions = []
    for col in columns:
        without = Counter(r[:col] + r[col + 1:] for r in rows)
        groups = defaultdict(set)
        for i, row in enumerate(rows):
            if without[row[:col] + row[col + 1:]] > 1:
                required[i].add(col)
            groups[row[col]].add(i)
        partitions.append(tuple(map(frozenset, groups.values())))

    # Check that each proposal's forced tests also suffice.
    for i, row in enumerate(rows):
        matches = [j for j, r in enumerate(rows)
                   if all(row[c] == r[c] for c in required[i])]
        check("D2 unique match", matches, [i])
    fixed = len(set.union(*required))

    @cache
    def depth(candidates):
        """Choose the best test against the most expensive possible answer."""
        if len(candidates) == 1:
            return 0
        best = fixed  # All forced columns together already separate every row.
        for groups in partitions:
            parts = [candidates & group for group in groups]
            if candidates in parts:
                continue  # The test reveals nothing on this subset.
            best = min(best, 1 + max(depth(part) for part in parts if part))
        return best

    adaptive = depth(frozenset(range(len(rows))))
    depth.cache_clear()
    return len(rows), max(map(len, required)), adaptive, fixed


def d3(active, targets):
    """Evaluate the capacity recurrence separately from the decision search."""
    gaps = [b - a for a, b in zip(targets, targets[1:])]
    runs = 1 + sum(gap > 1 for gap in gaps)
    capacity = [2]
    while capacity[-1] < active + 1:
        n = capacity[-1]
        span = longest = 0
        for gap in gaps:
            span = span + gap if gap <= n else 0
            longest = max(longest, span)
        capacity.append(2 * n + longest)
    return len(targets) + runs + len(capacity) - 2, capacity


def identify():
    cases = [
        (8, (1, 2, 3), (57, 4, 5, 10)),
        (8, (1, 9, 17), (57, 6, 8, 24)),
        (19, (1, 3, 8, 9), (286, 7, 8, 27)),
        (19, (1, 4, 8, 9), (286, 7, 9, 27)),
    ]
    print("active  targets  (classes, verify, adaptive, fixed)  capacities")
    for active, targets, expected in cases:
        result = costs(rank_table(active, targets))
        check("Supplement D table", result, expected)
        predicted, capacity = d3(active, targets)
        check("D3 vs direct minimax", predicted, result[2])
        print(active, targets, result, capacity, sep="  ")


# Article sections 2 and 7–9. A game is a map from count words to verdicts.
def children(game):
    prefixes = defaultdict(set)
    for word in game:
        for i in range(len(word)):
            prefixes[word[:i]].add(word[:i + 1])
    return prefixes


def preview(reference, virtual):
    """Alternate all legal disclosures and some legal reply. None means no win."""
    horizon = len(next(iter(reference)))
    left, right = children(reference), children(virtual)

    def wins(seen, sent, lead):
        if len(sent) == horizon:
            return reference[seen] == virtual[sent]
        if len(seen) < min(horizon, len(sent) + 1 + lead):
            return all(wins(child, sent, lead) for child in left[seen])
        return any(wins(seen, child, lead) for child in right[sent])

    return next((d for d in range(horizon + 1) if wins((), (), d)), None)


def first_queue(real):
    # W was registered before R. A clamp gives W a new ticket after R.
    previous = 1 if real else 0
    projected = 2 - (3 - 1)
    expiry = (max(previous, projected), 2 if projected <= previous else 0, "W")
    retry = (1, 1, "R")
    return [job[2] for job in sorted([expiry, retry])]


def retry_game(real, early):
    table = {}
    for attempts in product((0, 1), repeat=2):
        pending = first_queue(real)
        log = ["", ""]
        for epoch in range(2):
            for slot, attempt in enumerate(attempts):
                if epoch == (0 if early else slot) and attempt and pending:
                    log[epoch] += pending.pop(0)
            if epoch == 0 and "W" in log[0] and "R" in pending:
                pending.remove("R")
        counts = tuple(map(len, log))
        ran = "R" in "".join(log)
        check("same counts, same verdict", table.setdefault(counts, ran), ran)
    return table


def letters(real):
    pairs = {"X": ("AB", "AC"), "Y": ("AB", "BC"), "Z": ("AC", "BC")}
    first = first_queue(real)[0]
    table = {}
    for word in product((0, 1), repeat=5):
        deliver, a, b, pair, endpoint = word
        row = "XXYZ" if deliver and first == "R" else "XYXZ"
        table[word] = pairs[row[2 * a + b]][pair][endpoint]
    return table


def histogram(game):
    possible = defaultdict(set)
    for word, verdict in game.items():
        for i in range(len(word) + 1):
            possible[word[:i]].add(verdict)
    return Counter(tuple("".join(sorted(possible[word[:i]]))
                         for i in range(len(word) + 1)) for word in game)


def match():
    reference = retry_game(True, False)
    leads = [preview(reference, retry_game(real, early))
             for early in (False, True) for real in (True, False)]
    check("retry", leads, [0, None, 1, 1])
    print("Retry preview (split real, split stored, early real, early stored)", leads)

    real, stored = letters(True), letters(False)
    expected = {("ABC",) * 4 + (pair, letter): count
                for pair, count in [("AB", 6), ("AC", 6), ("BC", 4)]
                for letter in pair}
    for game in (real, stored):
        check("all prefixes", histogram(game), expected)
    print("32 words on each side. Matching counts per endpoint through AB=6 AC=6 BC=4.")

    # F and G on their own are the depth-four comparison from the note.
    f, g = [{w[1:]: label for w, label in game.items() if w[0]}
            for game in (real, stored)]
    check("depth four", histogram(f), histogram(g))
    check("depth four replay", [preview(f, g), preview(g, f)], [1, 1])
    leads = [preview(real, stored), preview(stored, real)]
    check("three letters", leads, [1, 0])
    print("Three-letter preview (real to stored, stored to real)", leads)

    # Check the paper's swap, the field guide's chosen columns and reverse play.
    for (first, a, b, y, z), verdict in real.items():
        reply = (first, b, a, y, z) if first else (first, a, b, y, z)
        check("swap", stored[reply], verdict)
        row = "XXYZ" if first else "XYXZ"
        column = {"X": (0, 0), "Y": (0, 1), "Z": (1, 1)}[row[2 * a + b]]
        check("canonical column", stored[(0,) + column + (y, z)], verdict)
    for word, verdict in stored.items():
        check("skip first", real[(0,) + word[1:]], verdict)

    for letter in "ABC":
        h, v = [{w: label == letter for w, label in game.items()}
                for game in (real, stored)]
        check("binary grouping", [preview(h, v), preview(v, h)], [0, 0])
    print("All three binary groupings match immediately both ways.")


if __name__ == "__main__":
    identify()
    match()
