"""Local checker. Imports only the fixed wire grammar from the clock study."""
from functools import cache
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'39'))
from language import parse,encode,require,integer,catalog,fingerprint,MAX_OUTPUT


def paths(node,steps=()):
    op=node[0]
    if op=='stop':
        yield node[1],steps
    elif op=='withdraw':
        yield from paths(node[3],steps+((node[1],node[2],None),))
    else:
        for answer in (False,True):
            yield from paths(node[3+answer],steps+((node[1],node[2],answer),))


def priority(tape,job,index):
    method,target,_=job
    old=0
    for t,(active,wall) in enumerate(tape,1):
        if method=='until' and wall>=target:
            projected=active-(wall-target)
            if projected<=old:
                return t,old,1,target,index
            return t,projected,0,0,index
        if method=='after' and active>=target:
            return t,target,0,0,index
        old=active
    return len(tape)+1,0,0,0,index


def instructions(order,jobs,path,rule,delay):
    info=[]
    for t,_,_,_,i in order:
        end=jobs[i][2]
        last_no=0
        first_yes=None
        for when,j,answer in path:
            if i!=j:
                continue
            if answer is None:
                end=min(end,when)
            elif answer:
                first_yes=when if first_yes is None else min(first_yes,when)
            else:
                last_no=max(last_no,when)
        own=min(first_yes,end) if first_yes is not None else None
        window=None
        if t+delay<=end:
            if rule=='P':
                own=min(own,t+delay) if own is not None else t+delay
            elif rule=='F':
                window=t+delay
        info.append((t,end,last_no,own,window))
    return info


def rows(block,width):
    require(type(block) is list,'row list')
    items=set()
    for row in block:
        require(type(row) is list and len(row)==width and all(type(i) is int for i in row),'row')
        key=tuple(row)
        require(key not in items,'duplicate fact')
        items.add(key)
    return items


def examine(c,side,proof,leaves):
    cfg=c[side]
    T=len(cfg['tape'])
    order=sorted(priority(cfg['tape'],job,i) for i,job in enumerate(c['jobs']))
    tables=[instructions(order,c['jobs'],path,cfg['rule'],cfg['delay']) for _,path in leaves]
    labels=[token for token,_ in leaves]

    @cache
    def edges(i,t,p,e):
        require(0<=i<len(leaves) and 0<=t<T and
                ((p,e)==(-1,0) or (0<=p<len(order) and 1<=e<=t)),'bad state')
        now=t+1
        jobs=tables[i]
        ready=[j for j in range(p+1,len(jobs)) if jobs[j][0]<=now<=jobs[j][1]]
        out={}
        for k in range(1+min(cfg['slots'].count(now),len(ready))):
            chosen=ready[:k]
            if any(now<=jobs[j][2] for j in chosen):
                continue
            last,when=(chosen[-1],now) if chosen else (p,e)
            if all((own!=now or last>=j) and (window!=now or when>=r)
                   for j,(r,_,_,own,window) in enumerate(jobs)):
                out[k]=(last,when)
        return out

    def trace(i,counts):
        require(type(counts) is list and len(counts)==T and all(type(k) is int for k in counts),'counts')
        state=(-1,0)
        for t,k in enumerate(counts):
            state=edges(i,t,*state).get(k)
            if state is None:
                return False
        return True

    dead=rows(proof['dead'],4)
    for i,t,p,e in dead:
        for z in edges(i,t,p,e).values():
            require((i,t+1,*z) in dead,'open dead claim')
    runs=proof['runs']
    require(type(runs) is list and len(runs)==len(leaves),'missing leaf')
    live={}
    for i,run in enumerate(runs):
        if run is None:
            require((i,0,-1,0) in dead,'missing dead root')
        else:
            require(trace(i,run),'bad witness')
            live.setdefault(labels[i],[]).append(i)

    def check_bound(pair):
        fork=proof['fork']
        require(set(fork)=={'cut','d','plays'},'fork fields')
        d,plays=fork['d'],fork['plays']
        require(integer(d,1,T) and type(plays) is list and len(plays)==2,'split')
        for a,seq in zip(pair,plays):
            require(any(trace(i,seq) for i in live[a]),'wrong endpoint')
        require(plays[0][:d-1]==plays[1][:d-1] and plays[0][d-1]!=plays[1][d-1],'split witness')
        cut=rows(fork['cut'],5)
        if not cut and d==max(cfg['slots'],default=0):
            return d  # No actual count can differ beyond the last opportunity.
        left,right=[set(live[label]) for label in pair]
        for i in left:
            for j in right:
                require((i,j,0,-1,0) in cut,'uncovered roots')
        for i,j,t,p,e in cut:
            require(i in left and j in right and t<d,'cut extent')
            a,b=edges(i,t,p,e),edges(j,t,p,e)
            for k in a.keys() & b.keys():
                if (i,t+1,*a[k]) in dead or (j,t+1,*b[k]) in dead:
                    continue
                require(a[k]==b[k] and (i,j,t+1,*a[k]) in cut,'uncovered continuation')
        return d
    return sorted(live),check_bound


def kernel(case,document):
    """Caller supplies a valid case. Do not infer validity of arbitrary calendars here."""
    require(set(document)=={'sha256','claim','evidence'} and
            document['sha256']==fingerprint(case),'wrong case')
    evidence=document['evidence']
    q=case['question']
    keys=['reference'] if q=='safety' else ['reference','virtual']
    require(set(evidence)==set(keys),'side fields')
    leaves=list(paths(case['program']))
    facts={k:examine(case,k,evidence[k],leaves) for k in keys}
    empty=[k for k in keys if not facts[k][0]]
    h=facts['reference'][0]
    fields={'runs','dead'}
    if empty:
        claim=dict(status='infeasible',sides=empty)
    else:
        target=case['allow'] if q=='safety' else facts['virtual'][0]
        gap=sorted(set(h)-set(target))
        if gap:
            claim=dict(status='refuted',outside=gap)
        elif q!='causal':
            claim=dict(status='certified')
        else:
            require(len(h)<=2,'unsupported causal claim')
            delta=0
            if len(h)==2:
                fields.add('fork')
                dh,dv=(facts[k][1](h) for k in keys)
                delta=max(0,dh-dv)
            claim=dict(status='refuted' if delta else 'certified',preview=delta)
    require(all(set(evidence[k])==fields for k in keys),'proof fields')
    require(encode(claim)==encode(document['claim']),'false claim')
    return True


def verify(data,document):
    try:
        case=parse(data)
        catalog(case)
        return kernel(case,parse(document,MAX_OUTPUT))
    except (ValueError,IndexError,TypeError,KeyError,RecursionError):
        return False


if __name__=='__main__':
    valid=verify(*(Path(f).read_bytes() for f in sys.argv[1:]))
    print('valid' if valid else 'invalid')
    raise SystemExit(0 if valid else 1)
