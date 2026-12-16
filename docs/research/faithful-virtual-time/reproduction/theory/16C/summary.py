"""Exact integer serial policies. None denotes bottom S, an empty cut, or the sink
in the corresponding type. Labels are strings. The unbounded interface is default.
"""
from itertools import combinations, count
from typing import NamedTuple, Optional


class View(NamedTuple):
    a: int = 0
    S: Optional[int] = None
    used: frozenset = frozenset()
    D: tuple = ()  # labels
    F: tuple = ()  # (label, deadline)
    U: tuple = ()  # (label, target)
    R: tuple = ()  # committed labels for B
    z: bool = False
    T: tuple = ()  # rows in D then F order, columns in U order


def labels(entries):
    return tuple(i for i, _ in entries)


def admitted(v):
    return v.D + labels(v.F)


def live(v):
    return frozenset(admitted(v) + labels(v.U) + v.R) if v else frozenset()


def normalize(policy, v, names=None):
    if names is not None and len(v.used) == len(names):
        if policy == "B" and not v.F:
            return v._replace(D=v.D + v.R, R=())
        return v._replace(z=False)
    return v


def project(policy, state, names=None):
    """Only this conversion sees raw deadlines of due work or ticket numbers."""
    if state is None:
        return None
    a, S, C, Q, U, committed, used, _ = state
    D = tuple(i for i, q, _ in Q if q <= a)
    F = tuple((i, q) for i, q, _ in Q if q > a)
    targets = tuple((j, x) for j, x, _ in U)
    T = ()
    if policy == "P" and U:
        T = tuple(tuple(None if q <= C else q - (t < b) for _, _, b in U)
                  for _, q, t in Q)
    return normalize(policy, View(a, S, used, D, F, targets, committed,
                                 policy == "P" and bool(U) and C == a, T), names)


def pack(T):
    """Canonical linear-slot representation. Empty tuple means no cells."""
    if not T:
        return ()
    high_counts = [0] * len(T[0])
    code = []
    for row in T:
        if len(set(row)) == 1:
            code.append((row[0], 0))
            continue
        lo = min(row)
        assert max(row) == lo + 1
        k = 0
        for c, t in enumerate(row):
            if t > lo:
                high_counts[c] += 1
                k += 1
        code.append((lo, k))
    perm = tuple(sorted(range(len(high_counts)), key=lambda c: -high_counts[c]))
    return perm, tuple(code)


def unpack(code):
    if not code:
        return ()
    perm, rows = code
    result = []
    for lo, k in rows:
        row = [lo] * len(perm)
        for c in perm[:k]:
            row[c] += 1
        result.append(tuple(row))
    return tuple(result)


def observe(policy, v, w):
    H = w if v.S is None else max(v.S, w)
    k = sum(x <= H for _, x in v.U)
    reached, U = v.U[:k], v.U[k:]
    if policy == "B":
        return v._replace(S=H, U=U, R=v.R + labels(reached))
    # Merge two sorted lists by their cross comparisons alone.
    D = []
    r = 0
    for c, (j, x) in enumerate(reached):
        p = v.a - H + x
        while r < len(v.D):
            cut = v.T[r][c]
            if cut is not None and p <= cut:
                break
            D.append(v.D[r])
            r += 1
        D.append(j)
    D.extend(v.D[r:])
    T = ()
    if U:
        T = ((None,) * len(U),) * len(D) + tuple(row[k:] for row in v.T[len(v.D):])
    return v._replace(S=H, U=U, D=tuple(D), z=bool(U), T=T)


def insert(entries, i, q):
    k = sum(key <= q for _, key in entries)
    return entries[:k] + ((i, q),) + entries[k:]


def advance(policy, v, action, names=None, limit=None):
    """Return (output, new view) on the declared alphabet using only the view."""
    if v is None:
        return "refusal", None
    P = policy == "P"
    op = action[0]
    if op == "active":
        return v.a, v
    if op == "waiting":
        return len(live(v)), v
    out = "ok"
    if op == "look":
        v = observe(policy, v, action[1])
        out = v.S
    elif op == "step":
        a = v.a + action[1]
        if limit is not None and a > limit:
            return "refusal", None
        k = sum(q <= a for _, q in v.F)
        v = v._replace(a=a, D=v.D + labels(v.F[:k]), F=v.F[k:], z=v.z and a == v.a)
    elif op == "serve":
        if v.U:
            v = observe(policy, v, action[1])
        D = v.D + v.R
        out = ("dispatch", D[0]) if D else "idle"
        v = v._replace(D=D[1:], R=(), T=v.T[1:] if D else v.T)
    elif op == "cancel":
        i = action[1]
        D = tuple(h for h in v.D if h != i)
        F = tuple(e for e in v.F if e[0] != i)
        U = tuple(e for e in v.U if e[0] != i)
        R = tuple(h for h in v.R if h != i)
        T = ()
        if P and U:
            T = tuple(tuple(t for t, (j, _) in zip(row, v.U) if j != i)
                      for h, row in zip(admitted(v), v.T) if h != i)
        v = v._replace(D=D, F=F, U=U, R=R, T=T, z=v.z and bool(U))
    else:
        assert op in ("after", "until")
        i, value = action[1:3]
        if i in v.used:
            return "refusal", None
        if value is None:
            return "RangeError", v
        out = ("registered", i)
        v = v._replace(used=v.used | {i})
        if op == "until":
            v = observe(policy, v, action[3])
        if op == "until" and value > v.S:
            U = insert(v.U, i, value)
            T = ()
            if P:
                k = labels(U).index(i)
                rows = [(None,) * len(U)] * len(v.D)
                for r, (_, q) in enumerate(v.F, len(v.D)):
                    old = v.T[r] if v.U else ()
                    rows.append(old[:k] + (q - 1,) + old[k:])
                T = tuple(rows)
            v = v._replace(U=U, z=P, T=T)
        else:
            q = v.a if op == "until" else v.a + value
            if limit is not None and q > limit:
                return "refusal", None
            D = v.D + (i,) if q == v.a else v.D
            F = v.F if q == v.a else insert(v.F, i, q)
            T = v.T
            if P and v.U:
                r = (D + labels(F)).index(i)
                cut = None if q == v.a and v.z else q
                T = T[:r] + ((cut,) * len(v.U),) + T[r:]
            v = v._replace(D=D, F=F, T=T)
    return out, normalize(policy, v, names)


def separate(policy, v, u, names=None):
    """Return a distinguishing action tuple, or None on equal canonical views."""
    if v == u:
        return None
    if v is None or u is None or v.a != u.a:
        return (("active",),)
    if v.used != u.used:
        return (("after", min(v.used ^ u.used), 0),)
    if v.S != u.S:
        floor = min(s for s in (v.S, u.S) if s is not None)
        w = floor - 1 if None in (v.S, u.S) else floor
        return (("look", w),)
    low = 0 if v.S is None else v.S
    L, M = live(v), live(u)
    if len(L) != len(M):
        return (("waiting",),)
    if L != M:
        return (("cancel", min(L ^ M)), ("waiting",))

    def isolate(*keep):
        return tuple(("cancel", i) for i in sorted(L.difference(keep)))

    def race(keep, a=v.a, w=low):
        delay = (("step", a - v.a),) if a > v.a else ()
        return isolate(*keep) + delay + (("serve", w),)

    def reversed_pair(xs, ys):
        for i, j in combinations(xs, 2):
            if ys.index(j) < ys.index(i):
                return i, j
        raise AssertionError("missing inversion")

    fv, fu, xv, xu = map(dict, (v.F, u.F, v.U, u.U))
    ready, other = v.D + v.R, u.D + u.R
    for i in sorted(L):
        if (i in ready) != (i in other):
            return race((i,))
        if fv.get(i) != fu.get(i):
            return race((i,), min(f[i] for f in (fv, fu) if i in f))
        if xv.get(i) != xu.get(i):
            return race((i,), w=min(xv[i], xu[i]))
    if ready != other:
        return race(reversed_pair(ready, other))
    if v.F != u.F:
        i, j = reversed_pair(labels(v.F), labels(u.F))
        return race((i, j), fv[i])
    if v.U != u.U:
        i, j = reversed_pair(labels(v.U), labels(u.U))
        return race((i, j), w=xv[i])

    pool = names if names is not None else (f"new{k}" for k in count())
    fresh = next((h for h in pool if h not in v.used), None)
    if policy == "B":
        i = min(set(v.D) ^ set(u.D))
        if fresh is None:
            j, q = v.F[0]
            return race((i, j), q)
        return isolate(i) + (("after", fresh, 0), ("serve", low))
    if v.z != u.z:
        assert fresh is not None
        j, x = v.U[0]
        return isolate(j) + (("after", fresh, 0), ("serve", x))
    for r, i in enumerate(admitted(v)):
        for c, (j, x) in enumerate(v.U):
            pair = v.T[r][c], u.T[r][c]
            if pair[0] != pair[1]:
                p = max(t for t in pair if t is not None)
                a = fv.get(i, v.a)
                return race((i, j), a, x + a - p)
    raise AssertionError("unnormalized or ill-formed input")
