"""Check the article, examples and proof copies after a build. Run without -O."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from html import unescape
from itertools import product
from pathlib import Path
from subprocess import check_output
from urllib.parse import urlsplit,unquote
import argparse, json, re

if not __debug__:
    raise SystemExit('Enable assertions')
root=Path(__file__).resolve().parent
name='what-your-fake-timers-arent-testing'
source=(root/'src/story.html').read_text()
html=(root/(name+'.html')).read_text()
notes=(root/'SOURCES.md').read_text()
evidence=root/'evidence'
demos=[(root/name).read_text() for name in ['retry.mjs','timeout.mjs','slots.mjs','autosave.mjs','attempt.test.mjs','try-it.mjs']]
runs=json.loads((root/'src/timeouts.json').read_text())
pdf=root/'output/pdf'/(name+'.pdf')
traces=json.loads((root/'src/observations.json').read_text())
options=argparse.ArgumentParser(description=__doc__)
options.add_argument('--proofs',type=Path)
args=options.parse_args()
assert source in html and '<script src' not in html and '<link ' not in html
assert all('/Users/' not in doc for doc in [source,html,notes,*demos])
assert not re.search(r'(src=|@import|url\((?!#))',html)
assert (root/'src/type.css').read_text() in html
demo_source=(root/'try-it.mjs').read_text().strip()
assert (root/'src/reader.js').read_text().replace('/*DEMO*/',demo_source.rsplit('\n',1)[0]).replace('/*OBSERVATIONS*/',json.dumps(traces)).replace('/*TIMEOUTS*/',json.dumps(runs)) in html

def compact(t): return ''.join(t.split()).replace('ﬁ','fi').replace('ﬀ','ff').replace('ﬂ','fl').replace('ﬃ','ffi')
def pages(path):
    page=check_output(['pdftotext','-layout',path,'-']).decode().strip().split(chr(12))
    assert len(page)==15, (path,len(page))
    return page

article=pages(pdf)
result_blocks=re.findall(r"<pre><code>({\s+kind:.*?})</code></pre>",source,re.S)
assert len(result_blocks)==2 and result_blocks[0]==result_blocks[1]
assert compact(result_blocks[0])=="{kind:'succeeded',value:'payload-1',attempt:1,elapsedMs:110}"
assert set(i+1 for i,p in enumerate(article) if compact(result_blocks[0]) in compact(p))=={2,7}
assert 'Ourtestfailedbecauseitexpectedaretry.' in compact(article[1]) and 'assert.equal(result.attempt, 2)' in (root/'timeout.mjs').read_text()
assert compact('100 ms  Timer comes due') in compact(article[0])
assert compact('100 ms  Client gives up') in compact(article[0])
assert compact('110 ms  Result ignored') in compact(article[0])
assert runs['punctual']['attempt']==runs['wake-first']['attempt']==2 and runs['reply-first']['attempt']==1
assert all(t in source for t in ('await driver.advance(110)','await deliver(1)','if (sent === current)'))
sentences=re.findall('^> (.+)$',notes,re.M)
assert len(sentences)==17
for i,part in enumerate(source.split('<section ')[1:]):
    for line in re.findall('<span data-note="[^"]+">(.*?)</span>',part):
        quote=unescape(re.sub('<[^>]+>','',line))
        assert sentences.count(quote)==1 and compact(quote) in compact(article[i]),(i,quote)
    for code in re.findall('<pre><code>(.*?)</code></pre>',part,re.S):
        code=re.sub(r'</?span(?: class="(?:ms|at)")?>','',code)
        if 'const start = 64.' not in code:
            assert any(compact(unescape(code)) in compact(demo) for demo in demos),code
        assert compact(unescape(code)) in compact(article[i])
print('17 exact quotations and the executable excerpts matched the corresponding PDF pages.')
links=0
for doc in [root/'SOURCES.md',root/'README.md',root/(name+'.html'),evidence/'edition-49.html']:
    text=doc.read_text()
    refs=re.findall(r'href="([^"]+)"',text) if doc.suffix=='.html' else re.findall(r'\]\(([^)]+)\)',text)
    for u in refs:
        link=urlsplit(u)
        if link.scheme:
            assert link.scheme=='https' and link.hostname
            continue
        target=(doc.parent/unquote(link.path)).resolve() if link.path else doc
        assert target.is_relative_to(root) and target.is_file(),u
        if link.fragment:
            assert 'id="'+unquote(link.fragment)+'"' in target.read_text(),u
        links+=1
print(links,'local links and fragments resolved. Remote references were not fetched.')

rows=(evidence/'run.txt').read_text().splitlines()
masks=['00','10','01','11']
for profile in ['default','deadline','exact']:
    for layout,retries in [('[1,1,2]',[]),('[1,2,2]',[6])]:
        prefix=f'{profile} {layout} masks 0..7 '
        observed,=[line[len(prefix):].split() for line in rows if line.startswith(prefix)]
        assert len(observed)==8 and [m for m,t in enumerate(observed) if 'E' in t]==list(range(1,8))
        assert [m for m,t in enumerate(observed) if 'R' in t]==retries
for profile in ['deadline','exact']:
    for k,label in zip(['split','cached','early','cachedEarly'],['real split','stored split','real early','stored early']):
        assert ' '.join([profile,label]+[traces[k][m] for m in masks]) in rows
for m in masks:
    cells=''.join('<td>'+traces[k][m].replace('-','·').replace('/',' / ')+'</td>' for k in ['split','cached'])
    assert cells in source
for pair,actions in traces['send'].items():
    assert set(actions)==set(masks)
    assert all(v==(pair=='00' and m!='00') for m,v in actions.items())
    assert f'<td>{pair[0]}, {pair[1]}</td><td>3 of 4</td><td>{sum(actions.values())} of 4</td>' in source
assert '32 controlled executions.' in (evidence/'authorization.txt').read_text()
print('Recorded profiles agree on 16 traces. Both printed tables match the observations.')

def play(w,real):
    a,b,c,d,e=w
    x=('XXYZ' if real and a else 'XYXZ')[2*b+c]
    return {'X':['AB','AC'],'Y':['AB','BC'],'Z':['AC','BC']}[x][d][e]
words=list(product(range(2),repeat=5))
def bag(real):
    return Counter(tuple(''.join(sorted(set(play(w,real) for w in words if w[:i]==v[:i]))) for i in range(6)) for v in words)
assert bag(0)==bag(1)
assert bag(0)==Counter({('ABC',)*4+(pair,letter):count
                        for pair,count in [('AB',6),('AC',6),('BC',4)] for letter in pair})
for a,b,c,d,e in words:
    w=(a,b,c,d,e)
    assert play(w,1)==play((a,c,b,d,e) if a else w,0)
assert [play((1,0,1,1,0),k) for k in [1,0]]==['A','B']
for profile in ['deadline','exact']:
    assert profile+' S6 real stored '+' '.join(''.join(play(w,r) for w in words) for r in (1,0)) in rows
assert 'reply1@110 succeeded@110 accepted-age 110' in (evidence/'request.txt').read_text()
lines=(evidence/'request.txt').read_text().splitlines()
for key,label,attempt,age in [('punctual','punctual',2,25), ('wake-first','timeoutFirst',2,15),
                              ('reply-first','replyFirst',1,110)]:
    record=runs[key]
    assert f"{label} {record['trace']} accepted-age {age}" in lines
    times={k:int(t) for k,t in (part.split('@') for part in record['trace'].split())}
    assert times[f'reply{attempt}']-times[f'start{attempt}']==age
    assert record==dict(attempt=attempt,age=age,accepted=age<100,value=f'payload-{attempt}',trace=record['trace'])
assert (evidence/'precision.txt').read_text().count('wake then reply before reactions, winner 2')==3
assert '14' in notes and '18 qualifying references' in (evidence/'outcomes.txt').read_text()
assert 'six' in notes.lower() and 'All 120 archived decisions matched' in (evidence/'outcomes.txt').read_text()
assert all(x not in html for x in ['wedding','uploader','gallery','photograph','Can you skip this clock read?'])

u=Fraction(1,2**46)
for end in (228-2*u,228):
    active=64+u+end-128
    assert float(active)==164 and float(active)-float(64+u)==100-u
    assert (end-128<100)==(end!=228)
assert 100.-2**-48==100
assert (evidence/'precision.txt').read_text().count('public age 99.99999999999999')==2
scores=(evidence/'outcomes.txt').read_text()
for label,counts in [('named','4 4 16'),('pass','3 0 21')]:
    assert f'challenge {label} uncovered, positive preview, immediate {counts}' in scores
print('Five-bit puzzle, reaction times, rounding and both retrospective rows matched.')

# Read the listing from the actual PDF. Both runs must work with only Node globals.
snippet=source.split('<pre><code>',1)[1].split('</code></pre>',1)[0]
program=unescape(re.sub(r'</?span(?: class="(?:ms|at)")?>','',snippet))
assert program==demo_source
page_one=article[0]
printed=page_one[page_one.index('function demo('):page_one.index('demo(90)')+len('demo(90)')]
assert compact(printed)==compact(program)
for at in [90,110]:
    js=printed.replace('demo(90)',f'demo({at})')
    output=check_output(['node','--input-type=module','-e',js],cwd=root,text=True,timeout=6)
    events=[row.split() for row in output.splitlines()]
    order=[k for k,v in events]
    times={k:int(v) for k,v in events}
    assert order in [['work','result','timer'],['timer','work','result']]
    assert list(times.values())==sorted(times.values()) and times['result']>=110
    print(f'PDF listing demo({at})',times)

# Exercise the standalone tests, including the positive assertion in each.
check_output(['node','--test','autosave.mjs','attempt.test.mjs'],cwd=root)
turn=json.loads(check_output(['node','turn.mjs'],cwd=root))
assert [e['event'] for e in turn['events']]==['start','resolve','return','reply','control']
assert turn['events'][0]['ms']<100 and turn['events'][1]['ms']>=110
print('Standalone JavaScript tests passed. Native timer illustration in Node',turn)

if args.proofs:
    def raster(path):
        return sha256(check_output(['pdftoppm','-r','90',path])).hexdigest()
    for paper in ['Letter','A4']:
        base=args.proofs/(paper+'.pdf')
        ref=raster(base)
        for variant in ['-nojs','-answered']:
            copy=args.proofs/(paper+variant+'.pdf')
            assert pages(copy)==pages(base) and raster(copy)==ref,(paper,variant)
        for printed,original in zip(pages(base),article):
            assert compact(printed)==compact(original)
        print(paper, '15 pages. All text matches. Print images identical before interaction, after and without JS.')
