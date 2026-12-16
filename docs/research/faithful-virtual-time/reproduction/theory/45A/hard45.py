"""Translate a nonempty quantified CNF to two calendars with equal option-history histograms."""
import argparse
import json


def translate(prefix, clauses, spacing=1, *, negative=False):
    if not isinstance(prefix,str) or not prefix or any(c not in 'AE' for c in prefix):
        raise ValueError('nonempty prefix over A and E required')
    if type(spacing)!=int or spacing<1:
        raise ValueError('positive integer spacing required')
    n = len(prefix)
    if (not isinstance(clauses,(list,tuple)) or not clauses or
        any(not isinstance(c,(list,tuple)) or not 1<=len(c)<=3 or
            any(type(x)!=int or not 1<=abs(x)<=n for x in c) for c in clauses)):
        raise ValueError('nonempty 1-3 literal clauses over the quantified variables required')
    universals = [i+2 for i,q in enumerate(prefix) if q=='A']
    u,c = len(universals),len(clauses)
    k = (u+c).bit_length()
    m = 2*u+c+1
    first = 2+n+k
    size = first+2*m+2
    times = [1]+[2+spacing*i for i in range(size-1)]
    end = times[-1]

    def test(i,a,b):
        return ['inspect',end,i,a,b]

    def pair(letters, flip):
        a,b = (['stop',x] for x in letters)
        if flip:
            return test(size-1,test(1,a,b),test(1,b.copy(),a.copy()))
        return test(size-1,a,b)

    def tag(i, flip=False):
        def choose(code):
            left,right = (('AB','AC'),('AB','BC'),('AC','BC'))[code]
            return test(size-2,pair(left,flip),pair(right,flip))
        alpha = first+i
        beta = first+m+(i if negative else m-1-i)
        return test(alpha,test(beta,choose(0),choose(1)),test(beta,choose(1),choose(2)))

    def challenge(code):
        if not 1<=code<=u+c:
            return tag(0,True)
        if code<=u:
            return test(universals[code-1],tag(2*code-1),tag(2*code))
        variables = list(dict.fromkeys(clauses[code-u-1]))
        i = u+code
        if any(-x in variables for x in variables):
            return tag(i)
        fallback = tag(0)
        for x in reversed(variables):
            no,yes = fallback,tag(i)
            if x<0:
                no,yes = yes,no
            fallback = test(1+abs(x),no,yes)
        return test(0,fallback,tag(i))

    level = [challenge(code) for code in range(2**k)]
    for i in reversed(range(2+n,first)):
        level = [test(i,level[j],level[j+1]) for j in range(0,len(level),2)]
    def cal(slots):
        return dict(tape=[[i,i] for i in range(1,end+1)],slots=slots,rule='optional',delay=0)
    return dict(mode='calendar',question='causal',jobs=[['after',t,t] for t in times],
                reference=cal([1]+times[2:]), virtual=cal(times[1:]),
                program=level[0],allow=['A','B','C'])


def discarded(q):
    """Merge marker and switch into one choice after a preparatory look."""
    def swap(p):
        if p[0]=='stop':
            return p
        op,t,i,no,yes = p
        return [op,t,{0:1,1:0}.get(i,i),swap(no),swap(yes)]
    def side(read):
        t = len(q['reference']['tape'])
        tape = [[int(read),0]]+[[i,3] for i in range(2,t+1)]
        return dict(q['virtual'],tape=tape)
    return dict(q,jobs=[['until',1,2],['after',1,2]]+q['jobs'][2:],
                program=swap(q['program']),reference=side(True),virtual=side(False))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('prefix')
    p.add_argument('clauses',type=json.loads)
    p.add_argument('--spacing',default=1,type=int)
    p.add_argument('--discarded-zero',action='store_true')
    args = p.parse_args()
    q = translate(args.prefix,args.clauses,args.spacing)
    print(json.dumps(discarded(q) if args.discarded_zero else q,separators=(',',':')))
