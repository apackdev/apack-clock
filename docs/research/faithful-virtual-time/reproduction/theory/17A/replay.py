"""Exact replay costs and constructive queries. No experiments on import."""
from bisect import bisect_left
from dataclasses import dataclass
from itertools import pairwise


@dataclass(frozen=True)
class Agenda:
    a: int
    x: tuple

    def __post_init__(self):
        if (type(self.a) is not int or self.a < 2 or type(self.x) is not tuple or not self.x
                or any(type(v) is not int or v <= 0 for v in self.x)
                or any(i >= j for i, j in pairwise(self.x))):
            raise ValueError("require integer a >= 2 and increasing positive integer targets")

    def check(self, t):
        if (type(t) is not tuple or len(t) != len(self.x)
                or any(type(v) is not int or not 0 <= v <= self.a for v in t)
                or max(t)-min(t) > 1):
            raise ValueError("outside promised family")

    def rank(self, t, y):
        self.check(t)
        if type(y) is not int:
            raise ValueError("integer reading required")
        return sum(c >= self.a + x - y for x, c in zip(self.x, t))

    def layer(self, k):
        return {x+self.a-k for x in self.x} if 1 <= k <= self.a else set()

    def verify(self, t):
        self.check(t)
        return self.layer(max(t)) | self.layer(min(t)+1)

    def fixed(self):
        """Disjoint closed integer intervals, compressed."""
        start = self.x[0]
        end = start + self.a - 1
        for x in self.x[1:]:
            if x > end + 1:
                yield start, end
                start = x
            end = x + self.a - 1
        yield start, end

    def fixed_size(self):
        return sum(r-l+1 for l, r in self.fixed())

    def capacities(self):
        """Each entry is (capacity, first target for the next optimal split)."""
        n = 2
        while n < self.a+1:
            first = start = self.x[0]
            span = 0
            for left, right in pairwise(self.x):
                if right-left > n:
                    start = right
                if right-start > span:
                    first, span = start, right-start
            yield n, first
            n = 2*n + span
        yield n, None

    def depth(self):
        return len(self.verify((1,)*len(self.x))) + len(list(self.capacities())) - 2

    def identify(self, observe):
        """observe(y) replays one fresh copy and returns the count of walls ahead of D.
        Return the inferred behavior and transcript. Fail on incompatible observations.
        A compatible transcript alone never establishes the family promise.
        """
        m = len(self.x)
        caps, starts = zip(*self.capacities())
        log = {}
        lower, upper = [0]*m, [self.a]*m

        def ask(y):
            if y in log:
                return
            r = observe(y)
            if type(r) is not int or not 0 <= r <= m:
                raise ValueError("invalid rank")
            log[y] = r
            for j, x in enumerate(self.x):
                p = self.a+x-y
                if j < r:
                    lower[j] = max(lower[j], p)
                else:
                    upper[j] = min(upper[j], p-1)
            if max(lower) > min(upper)+1 or any(l > u for l,u in zip(lower,upper)):
                raise ValueError("inconsistent responses")

        while (l := max(lower)) < (u := min(upper)):
            width = u-l+1
            i = bisect_left(caps, width)-1
            gap, x = (caps[i], starts[i]) if i >= 0 else (1, self.x[0])
            ask(self.a+x-l-gap)
            if max(lower)==l and min(upper)==u:
                raise ArithmeticError("split did not shrink")
        for y in sorted(self.layer(l) | self.layer(u+1)):
            ask(y)
        # Recover individual coordinates using the shared range-one constraint.
        floor, ceiling = max(lower)-1, min(upper)+1
        result = tuple(max(lo, floor) for lo in lower)
        if result != tuple(min(hi, ceiling) for hi in upper):
            raise ArithmeticError("incomplete identification")
        self.check(result)
        return result, log
