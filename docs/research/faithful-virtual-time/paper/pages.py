"""Rebuild outside the edition and compare text, outbound links and rendered pages."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from hashlib import sha256
import re
import reading


def pages(file):
    text=check_output(['pdftotext','-layout',file,'-']).decode()
    parts=text.rstrip('\n\f').split('\f')
    assert len(parts)==20 and all('Research edition 49' in p and p.strip().endswith(str(i))
        for i,p in enumerate(parts,1))
    assert '0009-0002-9831-4800' in parts[0]
    assert all(len(p.split())>=300 for p in parts)
    # The printed JavaScript must survive extraction without a changed token.
    code=re.findall(r'~~~js\n(.*?)~~~',reading.SOURCE.read_text(),re.S)[0]
    assert ''.join(code.split()) in ''.join(parts[6].split())
    assert '110 ms reply' in parts[13] and 'splitting an advance' in parts[7]
    assert r'\n\n' not in text and '\ufffd' not in text
    assert "Can a timestamp settle" in parts[14] and "application need to match" in parts[17]
    links=check_output(['pdfinfo','-url',file]).decode().splitlines()[1:]
    found={s.split()[-1] for s in links}
    assert len(found)==10 and found==set(re.findall(r'\]\((https://[^)]+)\)',reading.SOURCE.read_text()))
    return text, links, sha256(check_output(['pdftoppm','-r','96',file])).digest()


with TemporaryDirectory() as tmp:
    original=reading.PROJECT/reading.NAME
    reading.main(Path(tmp))
    comparison=pages(Path(tmp)/reading.NAME)
    assert pages(original)==comparison
    print('Rebuild matched page text, ten unique external destinations and all 20 rasters at 96 dpi.')
