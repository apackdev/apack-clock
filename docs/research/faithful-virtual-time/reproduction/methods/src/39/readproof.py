"""Read proofs without the producer, earlier solvers or the trial oracle."""
from pathlib import Path
import sys
from language import catalog,require,encode,YES,NO,parse,fingerprint,MAX_OUTPUT


def leaf_paths(p,prefix=''):
    if p[0]=='stop':
        yield prefix,p[1]
    elif p[0]=='withdraw':
        yield from leaf_paths(p[3],prefix)
    else:
        for b in (0,1):
            yield from leaf_paths(p[3+b],prefix+str(b))


def legal(c,name):
    """Tree of all viable dispatch-count histories. Suppress idle placements."""
    s=c[name]
    h=len(s['tape'])
    def rank(j):
        method,x,_=c['jobs'][j]
        prev=0
        for t,(a,w) in enumerate(s['tape'],1):
            if method=='after' and a>=x:
                return t,x,0,0,j
            if method=='until' and w>=x:
                proj=a-w+x
                if proj<=prev:
                    return t,prev,1,x,j
                return t,proj,0,0,j
            prev=a
        return h+1,0,0,0,j
    order=sorted(range(len(c['jobs'])),key=rank)
    starts={i:rank(i)[0] for i in order}
    paths=set()

    def walk(t,live,done,last,p,bits):
        if t>h:
            paths.add(bits)
            return (p[1],bits)
        ready=[i for i in order if i in live and starts[i]<=t]
        result={}
        for k in range(min(len(ready),s['slots'].count(t))+1):
            seen=done.union(ready[:k])
            when=t if k else last
            if s['rule']!='optional' and any(
                starts[i]+s['delay']==t and (i not in seen if s['rule']=='P' else when<starts[i])
                for i in live):
                continue
            remaining=live.difference(seen)
            pc,answers=p,bits
            while pc[0]!='stop' and pc[1]==t:
                if pc[0]=='inspect':
                    b=int(pc[2] in seen)
                    answers+=str(b)
                    pc=pc[3+b]
                else:
                    remaining.discard(pc[2])
                    pc=pc[3]
            tail=walk(t+1,{i for i in remaining if c['jobs'][i][2]>t},seen,when,pc,answers)
            if tail:
                result[k]=(ready[:k],tail)
        return result
    tree=walk(1,set(order),set(),0,c['program'],'')
    require(tree,'no legal '+name)
    return tree,paths


def check_rows(c,name,rows):
    tree,hits=legal(c,name)
    leaves=list(leaf_paths(c['program']))
    require(type(rows) is list and len(rows)==len(leaves),'incomplete ledger')
    verdicts=set()
    slots=c[name]['slots']
    for (bits,v),row in zip(leaves,rows):
        expected={'path':bits,'verdict':v}
        if bits not in hits:
            expected['blocked']=True
        else:
            node=tree
            dispatch=row['dispatch']
            require(type(dispatch) is list and len(dispatch)<=len(slots),'bad schedule length')
            idx=[pair[0] for pair in dispatch]
            require(all(type(i) is int and 1<=i<=len(slots) for i in idx)
                    and sorted(set(idx))==idx,'illegal slot')
            applied=[]
            for t in range(1,len(c[name]['tape'])+1):
                used=[j for j in idx if slots[j-1]==t]
                fired,node=node[len(used)]
                applied.extend([pos,i] for pos,i in zip(used,fired))
            require(node==(v,bits),'wrong path')
            expected['dispatch']=applied
            verdicts.add(v)
        require(encode(row)==encode(expected),'bad leaf or dispatch')
    return verdicts
#


def check_moves(c,evidence,ok):
    trees=[legal(c,name)[0] for name in ('reference','virtual')]
    require(set(evidence)=={'player','moves'} and evidence['player']==('virtual' if ok else 'reference'),
            'strategy owner')
    def walk(pair,side,node):
        if type(pair[0]) is tuple and type(pair[1]) is tuple:
            left,right=pair[0][0],pair[1][0]
            require(node==[left,right] and (left==right)==ok,'bad terminal pair')
            return
        legal_moves=pair[side]
        require(type(node) is list and all(type(z) is list and len(z)==2
                and type(z[0]) is int for z in node),'bad decision')
        keys=[a for a,_ in node]
        require(len(keys)==1 if side==int(ok) else keys==sorted(legal_moves),'missing response')
        for k,child in node:
            new=pair.copy()
            new[side]=legal_moves[k][1]
            walk(new,1-side,child)
    walk(trees,0,evidence['moves'])


def check(c,artifact):
    require(set(artifact)=={'status','evidence','sha256'} and artifact['sha256']==fingerprint(c),
            'wrong input digest or fields')
    require(artifact['status'] in (YES,NO),'no definitive claim')
    if c['mode']=='split':
        sys.path.insert(0,str(Path(__file__).resolve().parent/'splits'))
        from split_review import verify
        require(verify(c,{k:artifact[k] for k in ('status','evidence')}),'invalid split proof')
        return
    catalog(c)
    e=artifact['evidence']
    ok=artifact['status']==YES
    if c['question']=='causal':
        check_moves(c,e,ok)
        return
    left=check_rows(c,'reference',e['reference'])
    keys={'reference'}
    right=set(c['allow'])
    if c['question']=='coverage':
        keys.add('virtual')
        right=check_rows(c,'virtual',e['virtual'])
    missing=left-right
    require(ok==(not missing),'incorrect polarity')
    if missing:
        keys.add('violating_verdict')
        require(e['violating_verdict']==min(missing),'incorrect witness')
    require(set(e)==keys,'ledger fields')


def verify(data,document):
    try:
        check(parse(data),parse(document,MAX_OUTPUT))
    except Exception:
        return False
    return True


if __name__=='__main__':
    if len(sys.argv)!=3:
        raise SystemExit('usage: readproof.py CASE PROOF')
    accepted=verify(*(Path(f).read_bytes() for f in sys.argv[1:]))
    print('valid' if accepted else 'invalid or unresolved')
    raise SystemExit(0 if accepted else 1)
