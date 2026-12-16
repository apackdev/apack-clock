"""Shortest split for a binary64 endpoint, encoded as raw hexadecimal bits."""
import argparse
import json
from dataclasses import asdict
from frontier import BINARY64 as f, shortest, frontier


def bits(value):
    f.require(value,True)
    return f"{f.key(value):016x}"


def predict(total,target,budget,limit):
    top,reject = frontier(total,budget)
    plan = shortest(total,target)
    record = dict(total=bits(total),threshold=bits(target),budget=budget,
                  maximum_success=bits(top),rejection_possible=reject is not None,
                  fewest_parts=plan.steps if plan else None,
                  reachable=bool(plan and plan.steps<=budget))
    if plan:
        if plan.steps<=limit:
            record["witness"] = [bits(x) for x in plan.parts()]
        else:
            record["panels_in_ticks"] = [asdict(p) for p in plan.panels]
            record["slack_in_ticks"] = plan.slack
    return record


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("total",help="nonnegative finite binary64 encoding, in hex")
    p.add_argument("target",help="threshold encoding, 7ff0000000000000 for overflow")
    p.add_argument("budget",type=int,help="positive maximum number of calls")
    p.add_argument("--expand",type=int,default=64,help="materialize witnesses up to this length")
    args = p.parse_args()
    try:
        print(json.dumps(predict(f.decode(int(args.total,16)),f.decode(int(args.target,16)),
                                 args.budget,args.expand),indent=2))
    except ValueError as err:
        p.error(str(err))
