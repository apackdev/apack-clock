"""Generate proofs by path constraints or a reduced decision game."""
from pathlib import Path
from dataclasses import replace
import sys
from language import YES,NO,refusal,catalog,require
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'34'))
from handoff import prepare,compile_batch
from timed import Inspect,Withdraw,Stop,paths
from obligations import restrict,summarize
from decision_game import Contract,solve as game


def compile_side(c,name):
    s=c[name]
    initial=[('look',0)]
    cuts={}
    for i,(op,target,end) in enumerate(c['jobs']):
        initial.append((op,str(i),target,0) if op=='until' else (op,str(i),target))
        cuts[str(i)]=end
    increments=[]
    prev=0
    for a,w in s['tape']:
        increments.append((a-prev,w))
        prev=a
    order,batch=compile_batch('P',prepare('P',initial),increments,s['slots'],cuts)
    ids=list(map(int,order))

    def map_tree(p):
        if p[0]=='stop':
            return Stop(p[1])
        cls=Inspect if p[0]=='inspect' else Withdraw
        return cls(p[1],ids.index(p[2]),*(map_tree(child) for child in p[3:]))
    return ids,batch,map_tree(c['program']),s['rule'],s['delay']


def ledger(ids,batch,tree,rule,delay):
    if rule=='P':
        batch=replace(batch,delay=delay)
    rows=[]
    hits=set()
    for v,tests,cuts in paths(batch,tree):
        row={'path':''.join(str(int(b)) for i,t,b in tests),'verdict':v}
        if rule=='F':
            machine=restrict(batch,tests,cuts,rule,delay)
            answer=summarize(machine)
            plan=None
            if answer.count:
                it=iter(machine.schedule(answer.word))
                plan=[next(it)+1 if answer.word & (1<<i) else None for i in range(len(ids))]
        else:
            plan=batch.latest(tests,cuts)
        if plan is None:
            row['blocked']=True
        else:
            hits.add(v)
            row['dispatch']=[[pos,ids[i]] for i,pos in enumerate(plan) if pos is not None]
        rows.append(row)
    return rows,hits
#


def strategy(h,v):
    answer=game(h,v)
    owner=int(answer.wins)
    levels={(t,side):(r,j) for r,(t,side,j) in enumerate(answer.order)}
    count=0

    def visit(epoch,side,x,y):
        nonlocal count
        count+=1
        require(count<=50000,'strategy artifact node limit')
        if epoch>h.batch.horizon:
            return [h.terminal[x],v.terminal[y]]
        state=(x,y)[side]
        if (epoch,side) in levels:
            r,j=levels[epoch,side]
            moves=(h,v)[side].layers[j][state]
            if side==owner:
                k=answer.moves[r,x,y]
                moves={k:moves[k]}
        else:
            moves={0:state}
        return [[k,visit(epoch+1,0,x,z) if side else visit(epoch,1,z,y)]
                for k,z in sorted(moves.items())]
    return answer.wins,{'player':('reference','virtual')[owner],
                        'moves':visit(1,0,h.start,v.start)}


def calendar(c):
    catalog(c)
    sides=['reference'] if c['question']=='safety' else ['reference','virtual']
    compiled={s:compile_side(c,s) for s in sides}
    evidence={}
    if c['question']=='causal':
        contracts=[]
        for s in sides:
            ids,b,tree,rule,delay=compiled[s]
            try:
                contracts.append(Contract(b,tree,rule,delay))
            except ValueError as err:
                if str(err)=='no legal execution':
                    return refusal('infeasible '+s)
                raise
        ok,evidence=strategy(*contracts)
    else:
        answers={}
        for s in sides:
            evidence[s],answers[s]=ledger(*compiled[s])
            if not answers[s]:
                return refusal('infeasible '+s)
        outside=answers['reference']-answers.get('virtual',set(c['allow']))
        ok=not outside
        if outside:
            evidence['violating_verdict']=min(outside)
    return {'status':YES if ok else NO,'evidence':evidence}
