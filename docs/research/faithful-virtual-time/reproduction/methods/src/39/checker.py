"""Produce a JSON answer. A separate reader checks a definitive claim."""
from pathlib import Path
import signal
import sys
from language import MAX_INPUT,MAX_OUTPUT,UNKNOWN,encode,fingerprint,parse,refusal,require


def predict(data):
    try:
        c=parse(data)
        require(type(c) is dict,'expected experiment object')
        if c.get('mode')=='split':
            sys.path.insert(0,str(Path(__file__).resolve().parent/'splits'))
            from split_proof import solve
            result=solve(c)
        else:
            from produce import calendar
            result=calendar(c)
        if result['status']!=UNKNOWN:
            result['sha256']=fingerprint(c)
        require(len(encode(result))<=MAX_OUTPUT,'proof byte limit')
        return result
    except (ValueError,TimeoutError) as err:
        return refusal(str(err)[:160])
    except Exception as err:
        return refusal('internal or resource failure: '+type(err).__name__)


def expire(*_):
    raise TimeoutError('elapsed time limit')


if __name__=='__main__':
    if len(sys.argv)>2:
        raise SystemExit('usage: checker.py [CASE]')
    signal.signal(signal.SIGALRM,expire)
    try:
        signal.setitimer(signal.ITIMER_REAL,5)
        if len(sys.argv)==2:
            with open(sys.argv[1],'rb') as stream:
                data=stream.read(MAX_INPUT+1)
        else:
            data=sys.stdin.buffer.read(MAX_INPUT+1)
        out=encode(predict(data))
    except (OSError,TimeoutError,MemoryError) as err:
        out=encode(refusal(type(err).__name__))
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
    sys.stdout.buffer.write(out+b'\n')
