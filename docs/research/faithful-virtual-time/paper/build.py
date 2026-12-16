"""Emit one offline article and supplement on standard output. Requires Pandoc."""
from pathlib import Path
from html import escape
import re
import subprocess

HERE = Path(__file__).resolve().parent
SOURCE = HERE
PARTS = {
    'article':'Article', 'guide':'Field guide', 'calendar':'Service and verdicts',
    'choices':'Choices and replay', 'evidence':'Evidence', 'README':'Proofs and sources',
    'histories': 'Serial histories',
    'orders': 'Ordering',
    'identification': 'Identification',
    'literature': 'Earlier search models',
    'request': 'The 110 ms reply',
    'classes': 'Counting types',
    'sharp': 'Small witnesses',
    'zero': 'The stored answer',
    'public45': 'A moved slot',
    'complexity': 'Hardness',
}

def filename(name):
    return 'companion/guide.md' if name=='guide' else name+'.md'

HEADER = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="Angel J Santiago">
<title>What a Virtual Clock Must Preserve · Article and technical supplement</title>
<style>
*{box-sizing:border-box}html{color:#1d2b35;background:#fcfcfa}
body{margin:0;font:1.13rem/1.57 Georgia,serif}
nav,small,table{font: .93rem/1.52 system-ui,sans-serif}
nav{position:fixed;inset:0 auto 0 0;background:#edf2f0;padding:2.4rem 1.3rem;width:16rem;overflow:auto}
nav a{display:block;padding:.37rem 0;text-decoration:none}
nav strong{display:block;margin:0 0 1.4em;border-bottom:1px solid #8fa8ac;padding-bottom:.7em}
nav details{margin-left:.65rem;font-size:.83rem}summary{cursor:pointer}
main{margin-left:16rem;padding:0 4.5vw}
article{min-width:0;max-width:49rem;margin:auto;padding:3.3rem 0 4rem;border-top:2px solid #498682}
h1,h2,h3{line-height:1.18;color:#162f46;text-wrap:balance}
h1{font-size:2.35rem;letter-spacing:-.025em;margin:.6em 0}
h2{scroll-margin-top:1rem;font-size:1.7rem;margin:1.9em 0 .6em}h3{font-size:1.32rem;margin:1.4em 0 .4em;color:#085f61}
#article h1+p{font-size:1.45rem;color:#085f61}
#article h1+p+p,#article h1+p+p+p,article:not(#article) h1+p{font: .96rem/1.55 system-ui,sans-serif}
a{color:#006764;text-underline-offset:.18rem;text-decoration-thickness:1px}
a:focus,a:hover{color:#883829;text-decoration:underline}
p,li,td,th,h2,h3{overflow-wrap:anywhere}li{margin:.5rem 0}
code{font-size:.88em;background:#eef2ee;padding:.1em .22em}
.wrap,pre,math[display=block]{max-width:100%;overflow-x:auto;margin:1.4rem 0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;border-left:3px solid #198078;background:#edf4f2;padding:.9rem 1rem;font: .95rem/1.52 ui-monospace,monospace}
pre code{white-space:inherit;background:transparent;padding:0;font:inherit}pre .kw,pre .cf,pre .im{color:#704323;font-weight:600}pre .st{color:#00675a}
pre .fu,pre .bu{color:#294d83}pre .co{color:#526466}
nav details .case{border-left:1px solid #83a7a3;padding:.2em 0 .2em .65em}
table{width:100%;border-collapse:collapse}th,td{padding:.55rem .72rem;vertical-align:top;text-align:left}
td{border-bottom:1px solid #bccfcc}th{background:#e4eeeb;color:#163941}
tr:nth-child(even){background:#f3f6f5}
math[display=inline]{display:inline-block;max-width:100%;overflow-x:auto;vertical-align:middle}math{font-family:"STIX Two Math","Latin Modern Math",math}
@media(max-width:58rem){nav{position:static;width:auto;padding:1rem 5vw}nav a{display:inline-block;margin-right:1em}nav details{margin:0}main{margin:0}article{padding-top:1.3rem}h1{font-size:2rem}table{min-width:31rem} nav strong{margin:0 0 .5rem}nav details{display:none}}
@media(max-width:38rem){pre{font-size:.84rem;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere;padding:.8rem .6rem}pre code{white-space:inherit}}
@media print{nav,small{display:none}main{margin:0;padding:0}article{border:0;break-before:page;padding:0}body{font-size:11pt}table{font-size:9pt}tr{break-inside:avoid}h2,h3{break-after:avoid}a{color:inherit}}
</style></head><body>"""

def render(name):
    process=subprocess.run(['pandoc','--fail-if-warnings','--from=gfm+tex_math_dollars',
        '--to=html5','--wrap=none','--mathml','--id-prefix='+name+'-'],
        text=True,input=(SOURCE/filename(name)).read_text(),capture_output=True)
    if process.returncode:
        raise ValueError(process.stderr)
    page=process.stdout
    if name=='guide':
        def rebase(m):
            from posixpath import normpath
            url=m[1]
            if ':' in url or url.startswith('#'):
                return m.group()
            return 'href="'+normpath('companion/'+url)+'"'
        page=re.sub(r'href="([^"]+)"',rebase,page)
    for other in PARTS:
        page=page.replace('href="'+filename(other)+'"', 'href="#'+other+'"')
    page=page.replace('href="reading.html"', 'href="#article"')
    page=page.replace('<table','<div class="wrap" tabindex="0"><table').replace('</table>','</table></div>')
    if name=='article':
        page=re.sub(r'\[([1-9](?:, [1-9])?)\]',r'<a href="#article-references-and-research-record">[\1]</a>',page)
    return page.replace('href="../reproduction/README.md"', 'href="../reproduction/guide.html"')

def main():
    pages={name:render(name) for name in PARTS}
    print(HEADER)
    print('<nav id="contents" aria-label="Contents"><strong>Virtual time<br>Research edition 49 RC1</strong>')
    for name,label in PARTS.items():
        print('<a href="#'+name+'">'+escape(label)+'</a>')
        if name in ('article','calendar','choices','guide'):
            print('<details><summary>Sections</summary>')
            for level,anchor,title in re.findall(r'<h([23]) id="([^"]+)">([^<>]+)</h[23]>',pages[name]):
                if level=='3' and name!='article':
                    continue
                if level=='3':
                    print('<a class="case" href="#'+anchor+'">'+title+'</a>')
                    continue
                print('<a href="#'+anchor+'">'+title+'</a>')
            print('</details>')
    print('<a href="report.pdf">Article PDF</a><a href="companion/companion.html">Try the experiments</a><a href="../index.html">Reading room</a></nav><main>')
    for name,page in pages.items():
        print('<article id="'+name+'">')
        print(page,end='')
        print('<small><a href="#contents">Contents</a> · <a href="'+filename(name)+'">Markdown source</a></small></article>')
    print('</main></body></html>')

def guide():
    body=subprocess.check_output(['pandoc','--fail-if-warnings','--from=gfm','--to=html5','--wrap=none',HERE.parent/'reproduction/README.md'],text=True)
    body=body.replace('<table','<div class="wrap" tabindex="0"><table').replace('</table>','</table></div>')
    print(HEADER.replace('What a Virtual Clock Must Preserve · Article and technical supplement','Reproduce the results'))
    print('<nav><strong>Virtual time</strong><a href="../index.html">Reading room</a><a href="../paper/reading.html">Article and proofs</a><a href="README.md">Markdown source</a></nav><main><article>')
    print(body)
    print('</article></main></body></html>')

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--guide']:
        guide()
        raise SystemExit
    main()
