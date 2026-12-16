"""From the integer serial history to an optional calendar and a decision."""
from pathlib import Path
import sys
sys.path.insert(1,str(Path(__file__).resolve().parents[1]/"16C"))
import summary as clock
from timed import Batch, Inspect, Withdraw, Stop, decide


def prepare(policy, actions):
    if policy not in ("P","B"):
        raise ValueError("unknown policy")
    state = clock.View()
    for action in actions:
        reply,state = clock.advance(policy,state,action)
        if state is None or reply=="RangeError":
            raise ValueError("failed preparation")
    return state


def compile_batch(policy, state, tape, slots, ends, delay=None):
    """tape gives (nonnegative active increment, integer wall sample) per epoch."""
    if policy not in ("P","B") or state is None or set(ends)!=clock.live(state):
        raise ValueError("declare one cutoff per live label")
    if policy=="B" and (state.U or state.R):
        raise ValueError("B handoff requires empty unresolved and committed lists")
    order = []
    jobs = []
    h = len(tape)
    for epoch,(step,wall) in enumerate(tape,1):
        if type(step) is not int or step<0 or type(wall) is not int:
            raise ValueError("expected exact deterministic epochs")
        _,state = clock.advance(policy,state,("step",step))
        _,state = clock.advance(policy,state,("look",wall))
        if state.D[:len(order)] != tuple(order):
            raise ArithmeticError("old due priority changed")
        for i in state.D[len(order):]:
            order.append(i)
            jobs.append((epoch,ends[i]))
    for i in sorted(set(ends)-set(order)):
        order.append(i)
        jobs.append((h+1,ends[i]))
    return tuple(order),Batch(tuple(jobs),tuple(slots),h,delay)


def retry(read):
    # Pending expiration and retry. The optional wall look returns zero.
    actions = [("until","W",1,0),("after","R",1),("step",1)]
    if read:
        actions.append(("look",0))
    state = prepare("P",actions)
    names,batch = compile_batch("P",state,((1,3),(0,3)),(1,2),{"W":2,"R":2})
    w,r = map(names.index,("W","R"))
    finish = Inspect(2,r,Stop("no retry"),Stop("retry"))
    client = Inspect(1,w,finish,Withdraw(1,r,finish))
    print("Earlier wall read",read,"priority","".join(names))
    for decision,slots in sorted(decide(batch,client).items()):
        trace = sorted((s,i) for i,s in zip(names,slots) if s is not None)
        print(" ",decision,trace)


if __name__=="__main__":
    for read in (False,True):
        retry(read)
