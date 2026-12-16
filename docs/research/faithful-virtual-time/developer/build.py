"""Build the offline essay. Optional browser and PDF checks use a temporary directory."""
import argparse
from pathlib import Path
import re, json, html, subprocess, tempfile
from io import BytesIO

HERE=Path(__file__).resolve().parent
SRC=HERE/'src'
NAME='what-your-fake-timers-arent-testing'
TITLE='What Your Fake Timers Aren’t Testing'
AUTHOR='Angel J Santiago'
OUT=HERE/(NAME+'.html')
PDF=HERE/'output/pdf'/(NAME+'.pdf')

def source_key(story):
    notes=json.loads((SRC/'notes.json').read_text())
    paper=(HERE/'evidence/edition-49.html').read_text()
    key=['# Sources for *What Your Fake Timers Aren’t Testing*',
         'Angel J Santiago · Independent Researcher · [ORCID 0009-0002-9831-4800](https://orcid.org/0009-0002-9831-4800)',
         'The [developer essay](what-your-fake-timers-arent-testing.html) adapts [What a Virtual Clock Must Preserve, Edition 49](evidence/edition-49.html#article). Page numbers below refer to the essay. Bracketed numbers refer to the [research bibliography](evidence/edition-49.html#article-references-and-research-record). The autosave example illustrates the same question in an editor. The request client, delivered payloads and callback logs come from controlled runs. No network request was sent.']
    seen=[]
    for page,section in enumerate(story.split('<section ')[1:],1):
        anchor=re.match('id="([^"]+)"',section)[1]
        for token,sentence in re.findall(r'<span data-note="([^"]+)">(.*?)</span>',section,re.S):
            title,destination,context=notes[token]
            assert f'id="{destination}"' in paper
            quote=html.unescape(re.sub('<[^>]+>','',sentence))
            key.extend([f'### [Page {page}]({NAME}.html#{anchor}) · [{title}](evidence/edition-49.html#{destination})',
                        '> '+quote,context])
            seen.append(token)
    assert seen==list(notes)
    key.append('The [disclosures](evidence/edition-49.html#article-scope-record-and-assistance) apply here too. AI assisted this adaptation, including the drawings, examples and internal review. Independent human review, external replication and priority assessment remain open.')
    (HERE/'SOURCES.md').write_text('\n\n'.join(key)+'\n')

def assemble():
    story=(SRC/'story.html').read_text()
    source_key(story)
    chapters=re.findall('<section id="(.*?)" data-nav="(.*?)">',story)
    assert len(chapters)==15
    nav=''.join(f'<a href="#{k}" data-index="{i:02d}">{label}</a>' for i,(k,label) in enumerate(chapters,1))
    # The same self-contained function runs in the console, Node and the live exercise.
    demo=(HERE/'try-it.mjs').read_text().strip()
    assert demo.endswith('\ndemo(90)')
    script=(SRC/'reader.js').read_text().replace('/*DEMO*/',demo.rsplit('\n',1)[0])
    script=script.replace('/*OBSERVATIONS*/',json.dumps(json.loads((SRC/'observations.json').read_text())))
    script=script.replace('/*TIMEOUTS*/',json.dumps(json.loads((SRC/'timeouts.json').read_text())))
    OUT.write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="author" content="{AUTHOR}">
<meta name="description" content="Your JavaScript client starts a 100 ms timer. The download takes 90 ms and parsing takes another 20. Will the client retry?">
<title>{TITLE} | What a Virtual Clock Must Preserve</title>
<style>
{(SRC/'type.css').read_text()}
</style>
</head>
<body id="top">
<nav class="nav" aria-label="Sections"><details><summary>Contents</summary><div>{nav}</div></details></nav>
<main>
{story}
</main>
<a class="jump" href="#top">Back to top ↑</a>
<script>
{script}
</script>
</body>
</html>
""")
    return chapters

def finalize(work,chapters):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    from pypdf import PdfReader, PdfWriter
    original=PdfReader(work/'Letter.pdf')
    assert len(original.pages)==len(chapters),'Check pagination before exporting'
    doc=PdfWriter(clone_from=original)
    for i,((key,title),p) in enumerate(zip(chapters,doc.pages)):
        width,height=map(float,(p.mediabox.width,p.mediabox.height))
        # Separate the optional notes from the main reading progress.
        layer=BytesIO()
        ink=Canvas(layer,pagesize=(width,height),invariant=1)
        left=(width-6.48*72)/2
        length = (6.48*72 + 3 - 9) / len(chapters)
        for j in range(len(chapters)):
            ink.setFillColor(HexColor('#b94528' if j==i else '#08756e' if j<i else '#d6ded9'))
            ink.rect(left+j*length+(9 if j>=7 else 0),height-34,length-3,2,stroke=0,fill=1)
        ink.showPage()
        ink.save()
        p.merge_page(PdfReader(layer).pages[0])
    doc.add_metadata({'/Title':TITLE,'/Author':AUTHOR,'/Subject':'What a Virtual Clock Must Preserve | JavaScript edition'})
    PDF.parent.mkdir(exist_ok=True,parents=True)
    with PDF.open('wb') as f: doc.write(f)
    exported=PdfReader(PDF)
    assert len(exported.pages)==len(chapters)
    for i,(key,_) in enumerate(chapters):
        dest=exported.named_destinations['/'+key]
        assert exported.get_destination_page_number(dest)==i
    for p in exported.pages:
        for ref in p.get('/Annots',[]):
            link=ref.get_object()
            if '/Dest' in link:
                assert link['/Dest'] in exported.named_destinations
            if '/A' in link:
                assert link['/A']['/URI']=='https://orcid.org/0009-0002-9831-4800'
    print('Created',PDF.name)

if __name__=='__main__':
    flags=argparse.ArgumentParser(description=__doc__)
    flags.add_argument('--print',action='store_true',dest='run')
    flags.add_argument('--checks',action='store_true')
    flags.add_argument('--keep',type=Path,help='Keep proofs and screenshots here')
    args=flags.parse_args()
    chapters=assemble()
    if args.run or args.checks:
        with tempfile.TemporaryDirectory(prefix='essay-') as temp:
            work=args.keep.resolve() if args.keep else Path(temp)
            work.mkdir(parents=True,exist_ok=True)
            subprocess.run(['node',SRC/'print.cjs',work,'all' if args.checks else 'print'],check=True,cwd=HERE)
            finalize(work,chapters)
