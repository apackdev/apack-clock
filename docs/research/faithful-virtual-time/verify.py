"""Check the extracted collection. Requires only Python and Node for the main replay."""
from argparse import ArgumentParser
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit,unquote

ROOT=Path(__file__).resolve().parent
REPRO=ROOT/'reproduction'
DEV=ROOT/'developer'
PAPER=ROOT/'paper'

def test(ok,name):
    if not ok: raise SystemExit('FAILED '+str(name))

def integrity():
    for root in (ROOT,DEV):
        names={}
        for line in (root/'SHA256SUMS').read_text().splitlines():
            h,n=line.split('  ',1)
            test(n not in names and re.fullmatch('[0-9a-f]{64}',h),line)
            names[n]=h
        files={}
        for f in root.rglob('*'):
            test(not f.is_symlink(),f)
            if f.name=='.DS_Store' or f==root/'SHA256SUMS': continue
            if f.is_file():
                name=f.relative_to(root).as_posix()
                files[name]=sha256(f.read_bytes()).hexdigest()
                test(files[name]==names.get(name),'unexpected or changed '+name)
        test(files==names,'missing '+str(set(names)-set(files)))
        print(root.name,len(files),'file hashes matched')

class Page(HTMLParser):
    def __init__(self,f):
        super().__init__()
        self.ids=set()
        self.links=[]
        self.file=f
        self.feed(f.read_text())
        self.close()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            test(a['id'] not in self.ids,(self.file,a['id']))
            self.ids.add(a['id'])
        for key in ('src','href'):
            if key in a:
                ref=a[key]
                test(tag=='a' or not urlsplit(ref).scheme or ref.startswith('data:'),'online dependency '+ref[:96])
                self.links.append(ref)

def links():
    pages={p:Page(p) for p in ROOT.rglob('*.html') if p!=DEV/'src/story.html'}
    docs={f:p.links for f,p in pages.items()}
    for f in ROOT.rglob('*.md'):
        docs[f]=re.findall(r'\]\(([^)\s]+)\)',f.read_text())
    n=0
    for f,refs in docs.items():
        for ref in refs:
            u=urlsplit(ref)
            if u.scheme in ('https','http','mailto','data'): continue
            test(not u.scheme and not u.netloc,(f,ref))
            target=(f.parent/unquote(u.path)).resolve() if u.path else f
            test(target.is_relative_to(ROOT) and target.exists(),(f.relative_to(ROOT),ref))
            if u.fragment and target in pages:
                test(unquote(u.fragment) in pages[target].ids,(f.relative_to(ROOT),ref))
            n+=1
    print(n,'local destinations checked, including HTML fragments')

def examples():
    count=0
    for f in PAPER.rglob('*.md'):
        text=f.read_text()
        test('rounds/' not in text and 'research root' not in text, f)
        for block in re.findall(r'~~~sh\n(.*?)~~~',text,re.S):
            for line in block.strip().splitlines():
                words=shlex.split(line)
                test(words[0] in ('python3','node'),line)
                name=words[2] if words[0]=='python3' else words[1]
                test(name.startswith('reproduction/') and (ROOT/name).is_file(),line)
                if '|' in words:
                    tail=words[words.index('|')+1:]
                    test(tail[:2]==['diff','-u'] and tail[-1]=='-' and (ROOT/tail[2]).is_file(),line)
                count+=1
    test(count>=20,count)
    print(count,'documented commands checked for local input files')

def run(where,*argv,data=None):
    return subprocess.check_output(argv,cwd=where,input=data,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})

def receipt(folder,output,*args):
    data=run(folder,*args)
    test(data==(folder/output).read_bytes(),folder/output)
    print('matched', (folder/output).relative_to(ROOT))

def replay():
    test(sys.version_info>=(3,10),'use Python 3.10 or later')
    test(__debug__ and not os.environ.get('PYTHONOPTIMIZE'),'run Python without optimization')
    print('Python',sys.version.split()[0], 'Node',run(ROOT,'node','--version').decode().strip())
    py=(sys.executable,'-B')
    for name in ['math','challenge','methods']:
        receipt(REPRO/name,'expected.txt',*py,'replay.py')
    for part,script,output in [('45A','types45','types'),('45A','sharp','sharp'),('45A','public45','public45'),
            ('45A','zero','zero'),('45A','checkhard','hard'),('49','boundaries','boundaries'),('45','retry','retry')]:
        receipt(REPRO/'theory'/part,output+'.txt',*py,script+'.py')
    for opts in (['AE'],['EA','--spacing','3','--discarded-zero']):
        folder=REPRO/'theory/45A'
        game=json.loads(run(folder,*py,'hard45.py',opts[0],'[[-1,2],[1,-2]]',*opts[1:]))
        test('reference' in game and 'virtual' in game,opts)
    folder=REPRO/'theory/17B'
    result=json.loads(run(folder,*py,'distinguish.py',data=(folder/'example.json').read_bytes()))
    test(result.get('probe')==dict(active=8,wall=13,left=2,right=1) and result.get('separating')==[[13,13]],'pair witness')
    print('matched separating probe at offset 13')
    clock=REPRO/'clock'
    for script,out in [('retry','duration'),('partition','partition'),('authorize','authorization'),('request','request'),
                       ('precision','precision'),('split','split')]:
        receipt(clock,out+'.txt','node',script+'.mjs')
    receipt(clock,'example.txt',*py,'split.py','3ff0000000000003','3ff0000000000004','3')
    run(DEV,'node','--test','attempt.test.mjs','autosave.mjs')
    with tempfile.TemporaryDirectory() as temp:
        tmp=Path(temp)
        shutil.copytree(REPRO/'vendor',tmp/'vendor')
        shutil.copyfile(REPRO/'package.json',tmp/'package.json')
        shutil.copyfile(tmp/'vendor/docs/technical-report/experiments/experiment-c/consumer.ts',tmp/'consumer.ts')
        for name in ['slots','retry','timeout']:
            shutil.copyfile(DEV/(name+'.mjs'),tmp/(name+'.mjs'))
        for source in (PAPER/'article.md',PAPER/'companion/guide.md'):
            code=re.findall(r'~~~js\n(.*?)~~~',source.read_text(),re.S)[0]
            (tmp/'printed.mjs').write_text(code)
            test(run(tmp,'node','printed.mjs')==b'E\n',source)
        timeouts=json.loads(run(tmp,'node','timeout.mjs','--with-controls'))
        test(timeouts['results']==json.loads((DEV/'src/timeouts.json').read_text()),'timeout schedules')
        test(run(tmp,'node','slots.mjs')==(clock/'duration.txt').read_bytes(),'developer slots')
        masks=['00','10','01','11']
        expected={k:dict(zip(masks,v.split())) for k,v in (
            ('split','-/- R/- -/R R/W'),('cached','-/- W/- -/W W/-'),
            ('early','-/- R/- R/- RW/-'),('cachedEarly','-/- W/- W/- WR/-'))}
        expected['send']={p:{m:p=='00' and m!='00' for m in masks} for p in ('00','03','30','33')}
        test(json.loads(run(tmp,'node','retry.mjs','--json'))==expected==json.loads((DEV/'src/observations.json').read_text()),'developer retries')
    print('matched printed code, client, slots, retry and developer tests')

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--integrity-only',action='store_true')
    args=parser.parse_args()
    integrity()
    links()
    examples()
    if not args.integrity_only: replay()
    print('OK')
