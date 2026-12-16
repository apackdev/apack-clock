"""Strict JSON boundary shared by the producer and the proof reader."""
from hashlib import sha256
import json

MAX_INPUT = 65536
MAX_OUTPUT = 2*1024*1024
YES,NO,UNKNOWN = 'certified','refuted','unresolved'


def require(b,reason):
    if not b:
        raise ValueError(reason)


def encode(obj):
    return json.dumps(obj,ensure_ascii=True,sort_keys=True,allow_nan=False,separators=(',',':')).encode()


def fingerprint(case):
    return sha256(encode(case)).hexdigest()


def parse(data,limit=MAX_INPUT):
    def pairs(items):
        d=dict(items)
        require(len(d)==len(items),'duplicate key')
        return d
    def invalid(_):
        raise ValueError('noninteger numeric literal')
    require(0<len(data)<=limit,'JSON byte limit')
    return json.loads(data.decode('utf8'),object_pairs_hook=pairs,parse_constant=invalid,parse_float=invalid)


def text(x):
    return type(x) is str and x.isascii() and 0<len(x)<=64


def integer(x,lo,hi):
    return type(x) is int and lo<=x<=hi


def vector(x,lo,hi):
    return type(x) is list and lo<=len(x)<=hi


def catalog(c):
    """Require the whole calendar experiment, even off the predicted path."""
    require(type(c) is dict and set(c)=={'mode','question','jobs','reference','virtual','program','allow'}
            and c['mode']=='calendar','unsupported experiment')
    require(c['question'] in ('safety','coverage','causal'),'unsupported question')
    require(vector(c['allow'],0,255) and all(map(text,c['allow'])) and len(set(c['allow']))==len(c['allow']),
            'invalid acceptable outcomes')
    h=None
    for key in ('reference','virtual'):
        s=c[key]
        require(type(s) is dict and set(s)=={'tape','rule','slots','delay'},'side fields')
        require(vector(s['tape'],1,8),'horizon')
        h=h or len(s['tape'])
        require(len(s['tape'])==h,'unequal horizons')
        prior=0
        for pair in s['tape']:
            require(vector(pair,2,2) and integer(pair[0],prior,2**40) and
                    integer(pair[1],-2**40,2**40),'invalid or decreasing sample')
            prior=pair[0]
        slots=s['slots']
        require(vector(slots,0,14) and all(integer(i,1,h) for i in slots)
                and slots==sorted(slots),'slot bounds or order')
        require(s['rule'] in ('P','F','optional') and integer(s['delay'],0,h)
                and (s['rule']!='optional' or s['delay']==0),'service rule or delay')
    require(vector(c['jobs'],0,12),'registration limit')
    for j in c['jobs']:
        require(vector(j,3,3) and j[0] in ('after','until') and integer(j[1],1,2**40)
                and integer(j[2],1,h),'registration method, target or cutoff')
    todo=[(c['program'],1,1)]
    size=0
    while todo:
        p,t,depth=todo.pop()
        size+=1
        require(size<=255 and depth<=28,'tree size or depth')
        require(vector(p,2,5),'client node')
        if p[0]=='stop':
            require(len(p)==2 and text(p[1]),'invalid verdict')
        else:
            require((p[0]=='inspect' and len(p)==5) or (p[0]=='withdraw' and len(p)==4),
                    'unsupported client operation')
            require(integer(p[1],t,h) and integer(p[2],0,len(c['jobs'])-1),'label or epoch')
            todo.extend((q,p[1],depth+1) for q in p[3:])
    return h


def refusal(reason):
    return {'status':UNKNOWN,'reason':reason}
