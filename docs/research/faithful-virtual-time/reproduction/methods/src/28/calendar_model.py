"""One finite priority queue. Input order gives priority. Bit zero is label one."""
from bisect import bisect_right
from dataclasses import dataclass


def indices(mask):
    if type(mask) is not int or mask < 0:
        raise ValueError("expected nonnegative mask")
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


@dataclass(frozen=True)
class Calendar:
    jobs: tuple
    slots: tuple
    need: tuple  # inclusive least delivered sets, or zero for impossibility

    @classmethod
    def build(cls, jobs, slots):
        jobs = tuple((r,c) for r,c in jobs)
        slots = tuple(slots)
        if any(type(t) is not int or t < 1 for p in jobs for t in p) or any(
                type(t) is not int or t < 1 for t in slots):
            raise ValueError("epochs must be positive integers")
        if any(a[0] > b[0] for a,b in zip(jobs,jobs[1:])) or any(
                a > b for a,b in zip(slots,slots[1:])):
            raise ValueError("unordered releases or slots")
        # One-based index of the last slot at or before each cutoff.
        last = [bisect_right(slots,c) for r,c in jobs]
        rows = []
        for i,(r,c) in enumerate(jobs):
            h = last[i]
            mask = 0
            if h and slots[h-1] >= r:
                mask = 1 << i
                for j in range(i-1,-1,-1):
                    if h <= last[j]:
                        h -= 1
                        if not h or slots[h-1] < jobs[j][0]:
                            mask = 0
                            break
                        mask |= 1 << j
            rows.append(mask)
        return cls(jobs,slots,tuple(rows))

    def validate(self, mask):
        if type(mask) is not int or not 0 <= mask < 1 << len(self.jobs):
            raise ValueError("word outside this label universe")

    def schedule(self, mask):
        """One greedy realization (zero-based slot indices), or None."""
        self.validate(mask)
        h, floor = 0, 1
        chosen = []
        for i,(r,c) in enumerate(self.jobs):
            if not mask & (1<<i):
                floor = max(floor,c+1)
                continue
            while h < len(self.slots) and self.slots[h] < max(floor,r):
                h += 1
            if h == len(self.slots) or self.slots[h] > c:
                return None
            chosen.append(h)
            h += 1
        return tuple(chosen)

    def obstruction(self, mask):
        """Return bit mask of one missing projection, or 0 for membership."""
        self.validate(mask)
        for i in indices(mask):
            row = self.need[i]
            if not row:
                return 1<<i
            missing = row & ~mask
            if missing:
                return (1<<i) | (missing & -missing)
        return 0


def compare(host, virtual):
    """Return None for inclusion. Otherwise supply the full word, slots and view."""
    if host.jobs != virtual.jobs:
        raise ValueError("queues differ")
    for principal in host.need:
        if principal and virtual.schedule(principal) is None:
            return principal, host.schedule(principal), virtual.obstruction(principal)
    return None
