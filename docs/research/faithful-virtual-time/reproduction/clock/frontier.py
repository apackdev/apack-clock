"""Inverse split problem. All quantities are nonnegative integer multiples of
the least subnormal. A Panel stores suffixes of the even and odd landing sites
in one spacing region. No floating arithmetic or package code is used.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Format:
    fraction: int = 52
    top: int = 2045

    def __post_init__(self):
        if self.fraction<2 or self.top<1:
            raise ValueError("need at least two fraction bits and two spacings")

    @property
    def base(self):
        return 1<<self.fraction

    @property
    def stop(self):
        return (self.top+2)*self.base  # +infinity key represents overflow

    @property
    def limit(self):
        return 2*self.base<<self.top

    def decode(self,k):
        if type(k) is not int or k<0 or k>self.stop:
            raise ValueError("outside the encoding")
        block,lo = divmod(k,self.base)
        return lo if not block else (self.base+lo)<<(block-1)

    def key(self,x):
        """Encoding of the downward projection, with an overflow marker."""
        if type(x) is not int or x<0:
            raise ValueError("expected integer units")
        if x>=self.limit:
            return self.stop
        e = max(0,x.bit_length()-1-self.fraction)
        return e*self.base+(x>>e)

    def value(self,x):
        return self.decode(self.key(x))

    def require(self,x,marker=False):
        if self.value(x)!=x or (not marker and x>=self.limit):
            raise ValueError("not a representable quantity")

    def nearest(self,x):
        k = self.key(x)
        if k==self.stop:
            return self.limit
        lo,hi = self.decode(k),self.decode(k+1)
        return lo if 2*x<lo+hi or (2*x==lo+hi and not k%2) else hi

    def step(self,x,h):
        self.require(h)
        if not 0<=x<self.limit:
            raise ValueError("advance after overflow")
        return min(self.limit,max(x+h,self.nearest(self.value(x)+h)))

    def gap(self,y):
        if y<=0:
            raise ValueError("positive landing required")
        return 1<<max(0,(y-1).bit_length()-1-self.fraction)

    def credit(self,y):
        g = self.gap(y)
        if g==1:
            return 0
        return g//2 - (y//g%2)*max(1,g>>(self.fraction+1))


BINARY64 = Format()


@dataclass(frozen=True)
class Panel:
    gap: int
    end: int
    evens: int
    odds: int

    def runs(self):
        """Yield (first, stride, count) of the selected indices in increasing order."""
        odd = self.end - (self.end+1)%2 - 2*(self.odds-1) if self.odds else self.end+1
        if self.evens:
            even = self.end - self.end%2 - 2*(self.evens-1)
            if even < odd:
                yield even,2,(odd-even+1)//2
        if self.odds:
            yield odd,1,self.end-odd+1


@dataclass(frozen=True)
class Plan:
    fmt: Format
    total: int
    target: int
    panels: tuple
    slack: int

    @property
    def steps(self):
        return 1+sum(p.evens+p.odds for p in self.panels)

    def landings(self):
        for p in self.panels:
            for j,d,n in p.runs():
                for i in range(n):
                    yield (self.fmt.base+j+i*d)*p.gap

    def parts(self):
        """Stream the exact witness. Last step rejects if target is the marker."""
        if not self.panels:
            yield self.total
            return
        x = None
        extra = self.slack
        for y in self.landings():
            if x is None:
                x = y-self.fmt.gap(y)
                yield x
            yield y-x-self.fmt.credit(y)+extra
            extra = 0
            x = y


def shortest(total,target,fmt=BINARY64):
    """Fewest steps reaching target, or None. The marker means first rejection."""
    fmt.require(total)
    fmt.require(target,True)
    if total>=target:
        return Plan(fmt,total,target,(),0)
    g = fmt.gap(target)
    if g==1 or total*2<=target:
        return None
    debt = target-total-fmt.credit(target)
    panels = []
    size = target//g-fmt.base
    final = True
    while g>1:
        available = size-int(final)
        take = []
        for count,value in ((available//2,g//2),
                            ((available+1)//2,g//2-max(1,g>>(fmt.fraction+1)))):
            number = min(count,(debt+value-1)//value) if debt>0 and value else 0
            debt -= number*value
            take.append(number)
        if final:
            take[size%2] += 1
        if sum(take):
            panels.append(Panel(g,size,*take))
        if debt<=0:
            return Plan(fmt,total,target,tuple(reversed(panels)),-debt)
        final = False
        size = fmt.base
        g //= 2
    return None


def frontier(total,budget,fmt=BINARY64):
    """Largest successful displayed endpoint and shortest overflow if affordable."""
    fmt.require(total)
    if type(budget) is not int or budget<1:
        raise ValueError("positive step budget required")
    low,high = fmt.key(total),fmt.stop
    rejection = shortest(total,fmt.limit,fmt)
    if rejection and rejection.steps<=budget:
        return fmt.decode(high-1),rejection
    while high-low>1:
        mid = (high+low)//2
        p = shortest(total,fmt.decode(mid),fmt)
        if p is not None and p.steps<=budget:
            low=mid
        else:
            high=mid
    return fmt.decode(low),None
