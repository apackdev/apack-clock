"""Write a local proof of a verdict set, inclusion, or binary preview result."""
from pathlib import Path
import sys
ROUNDS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROUNDS/'44A'))
from binary import START, graphs, live, split, common_step
from language import catalog, encode, parse, require, fingerprint, MAX_OUTPUT


def evidence(gs):
    # Leaf occurrence indexed by depth-first no-before-yes order.
    runs=[g.finish() if START in g.viable[0] else None for g in gs]
    dead=[[i,t,p,e] for i,g in enumerate(gs) for t,row in enumerate(g.raw)
          for p,e in sorted(row.keys()-g.viable[t])]
    return dict(runs=runs,dead=dead)


def bound(gs,available,pair):
    d,witnesses=split(available,pair)
    if d==max(gs[0].slots):
        return dict(d=d,plays=witnesses,cut=[])
    index={g:i for i,g in enumerate(gs)}
    cut=[]
    for a in available[pair[0]]:
        for b in available[pair[1]]:
            layer={START}
            for t in range(d):
                cut.extend([index[a],index[b],t,p,e] for p,e in sorted(layer))
                layer={child for state in layer for _,child in common_step(a,b,t,state)}
                if not layer:
                    break
            require(not layer,'unproved upper bound')
    return dict(d=d,plays=witnesses,cut=cut)


def construct(case):
    """Mathematical kernel. Caller supplies a valid explicit tree and calendars."""
    question=case['question']
    sides=('reference',) if question=='safety' else ('reference','virtual')
    machines={k:graphs(case,k) for k in sides}
    reachable={k:live(gs) for k,gs in machines.items()}
    facts={k:evidence(gs) for k,gs in machines.items()}
    if not all(reachable.values()):
        result=dict(status='infeasible',sides=[k for k in sides if not reachable[k]])
    else:
        h=sorted(reachable['reference'])
        target=case['allow'] if question=='safety' else reachable['virtual']
        gap=sorted(set(h)-set(target))
        if gap:
            result=dict(status='refuted',outside=gap)
        elif question!='causal' or len(h)==1:
            result=dict(status='certified')
            if question=='causal':
                result['preview']=0
        else:
            require(len(h)==2,'covered nonbinary game')
            for k in sides:
                facts[k]['fork']=bound(machines[k],reachable[k],h)
            delay=max(0,facts['reference']['fork']['d']-facts['virtual']['fork']['d'])
            result=dict(status='refuted' if delay else 'certified',preview=delay)
    return dict(sha256=fingerprint(case),claim=result,evidence=facts)


def emit(data):
    try:
        case=parse(data)
        catalog(case)
        answer=construct(case)
        require(len(encode(answer))<=MAX_OUTPUT,'artifact byte limit')
        return answer
    except (ValueError,RecursionError) as err:
        return dict(status='unresolved',reason=str(err))


if __name__=='__main__':
    data=Path(sys.argv[1]).read_bytes() if len(sys.argv)==2 else sys.stdin.buffer.read()
    print(encode(emit(data)).decode())
