"""Small counterfactuals for the service and choice notes. Standard library only."""
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product


def handoff():
    # A became eligible at 0. Neither its deadline nor its cutoff was extended.
    # The only prospective slot is at epoch 2. B may have answered at 0.
    def legal(rule, start, past=()):
        def answers(events):
            return any(start <= t <= start + 1 and (rule == 'first' or job == 'A')
                       for t, job in events)
        return {word for word in ((), ((2, 'A'),)) if answers(past + word)}

    for rule in ('individual', 'first'):
        assert not legal(rule, 0)
        assert legal(rule, 1) == {((2, 'A'),)}
        assert legal(rule, 1, ((0, 'B'),)) == legal(rule, 1)
    assert not legal('individual', 0, ((0, 'B'),))
    assert len(legal('first', 0, ((0, 'B'),))) == 2
    # W registered first. Two delays already due illustrate preservation of
    # their relative order even though the old due list is no longer a prefix.
    due = [(1, 2, 'D'), (1, 3, 'E')]
    p = 2 - (4 - 1)
    assert p <= 0
    after = sorted(due + [(0, 4, 'W')])
    assert [x[2] for x in after] == ['W', 'D', 'E']
    assert [x for x in after if x[2] != 'W'] == due
    print('At handoff the original deadline 1 is infeasible. A fresh deadline 2 is feasible.')
    print('Earlier B answers first response only. Initial look inserts W before D and E.')


def schedules(release, cutoff, slots):
    """Explicit attempts before applying any window promise."""
    n = len(release)
    for bits in product((0, 1), repeat=len(slots)):
        delivered = 0
        epochs = set()
        for yes, t in zip(bits, slots):
            if yes:
                for i in range(n):
                    if release[i] <= t <= cutoff[i] and not (delivered >> i) & 1:
                        delivered |= 1 << i
                        epochs.add(t)
                        break
        yield delivered, epochs


def verify_width(release, cutoff, slots, delays):
    n = len(release)
    runs = list(schedules(release, cutoff, slots))
    chain = [ts for ts in combinations(sorted(set(slots)), n)
             if release[-1] <= ts[0] and all(
                 ts[i] <= cutoff[i] < ts[i+1] for i in range(n-1))]
    full = 0
    for delay in delays:
        binding = [i for i in range(n) if release[i] + delay <= cutoff[i]]
        possible = {mask for mask, epochs in runs if all(
            any(release[i] <= t <= release[i] + delay for t in epochs) for i in binding)}
        # Excluding S takes every label iff every single toggle is attainable.
        hard = [s for s in range(1 << n) if s not in possible and
                all((s ^ (1 << i)) in possible for i in range(n))]
        criterion = binding == [n-1] and any(ts[-1] <= release[-1] + delay for ts in chain)
        assert hard == ([0] if criterion else []), (release, cutoff, slots, delay)
        assert criterion == (possible == set(range(1, 1 << n)))
        if hard:
            assert delay >= n-1
            full += 1
    return full


def width():
    slots = (1, 2, 3, 4)
    total = full = 0
    for release in combinations_with_replacement(range(1, 6), 4):
        for cutoff in product(slots, repeat=4):
            full += verify_width(release, cutoff, slots, range(5))
            total += 5
    assert (total, full) == (89600, 1)
    # All chosen slot epochs exist, but the earlier window defeats the singleton.
    assert verify_width((1,1,2), (2,3,4), (2,3,4), [2]) == 0
    assert verify_width((1,1,1), (2,3,4), (2,3,4), [3]) == 1
    assert verify_width((1,1,1), (2,3,4), (2,2,4), [3]) == 0
    print('One slot per epoch, four jobs, four epochs, delays 0 to 4.')
    print(total, 'compiled calendars,', full, 'requiring every label.')
    print('An earlier binding window or a missing middle epoch defeats the slot test.')


def trees():
    # Complete legal count tables, in lexical order. A strategy remembers the
    # entire disclosed prefix, including choices that received the same reply.
    X, Y, Z = 'ABAC', 'ABBC', 'ACBC'
    F, G, K = X+X+Y+Z, X+Y+X+Z, 'A'*16

    def records(table):
        width = len(table).bit_length() - 1
        assert len(table) == 1 << width
        bag = Counter()
        for i in range(len(table)):
            row = []
            for k in range(width, -1, -1):
                block = (i >> k) << k
                row.append(frozenset(table[block:block+(1 << k)]))
            bag[tuple(row)] += 1
        return bag

    def win(h, v, preview):
        @cache
        def choose(a, b):
            if len(b) == 1:
                return a == b
            # After i input and j output bits, the remaining tables have
            # sizes 2^(T-i), 2^(T-j). Disclose again while i <= j + preview.
            if len(a) > 1 and len(b) <= (len(a) << preview):
                return choose(a[:len(a)//2], b) and choose(a[len(a)//2:], b)
            return choose(a, b[:len(b)//2]) or choose(a, b[len(b)//2:])
        return choose(h, v)

    for h, v, reverse in ((F,G,False), (G+F,G+G,True), (K+F,K+G,False)):
        assert records(h) == records(v)
        assert not win(h,v,0) and win(v,h,0) == reverse
        assert win(h,v,1) and win(v,h,1)
    print('Equal complete records. F and G fail both ways, common G only forward, common K both ways.')


def encoding():
    # W has ticket 1, R ticket 2. A clamp replaces the W ticket by 3.
    def role(preparation):
        old_active = 0
        if preparation is not None:
            sample, wall = preparation
            assert wall < 1
            old_active = sample
        projected = 2 - (3 - 1)
        w = (old_active,3) if projected <= old_active else (projected,1)
        return 'switch' if w < (1,2) else 'marker'

    assert role((1,0)) == 'marker'
    assert role((0,0)) == role(None) == 'switch'
    for preview in (0,1,2,5,12):
        first_assignment = 2 + preview + 1
        h_tape = [(1,0)] + [(t,3) for t in range(2, first_assignment+1)]
        v_tape = [(0,0)] + h_tape[1:]
        assert [t for t in range(1,len(h_tape)+1) if h_tape[t-1] != v_tape[t-1]] == [1]
        # In each input the same two slots encode all four combinations.
        def prefixes(tape):
            out = {}
            for bit, assignment in product((0,1),repeat=2):
                word = (0, bit) + (0,)*preview + (assignment,)
                out[word] = (role(tape[0]) if bit else None, assignment)
            return out
        h, v = prefixes(h_tape), prefixes(v_tape)
        assert h.keys() == v.keys()
        for word in h:
            assert {h[w][1] for w in h if w[:2+preview] == word[:2+preview]} == {0,1}
            assert (h[word][0],v[word][0]) == (('marker','switch') if word[1] else (None,None))
    print('Slotless look at active 0 represents bypass. Epoch 2 sets marker or switch.')
    print('Both first assignment bits still possible at reply 2 for previews 0, 1, 2, 5 and 12.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    handoff()
    width()
    trees()
    encoding()
