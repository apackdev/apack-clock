"""Typeset the Markdown article. Supply a separate directory for an unsealed reading copy."""
from io import BytesIO
from pathlib import Path
import re
import subprocess
import argparse
from tempfile import TemporaryDirectory
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

PROJECT = Path(__file__).resolve().parent
SOURCE = PROJECT / 'article.md'
NAME = 'report.pdf'

PREAMBLE = r"""
\documentclass[11pt,letterpaper]{article}
\usepackage[margin=1.02in,top=.96in,bottom=.98in]{geometry}
\usepackage{amsmath,amssymb,unicode-math}
\usepackage{lmodern}
\setmainfont{STIXGeneral}
\setmathfont{STIX Two Math}
\setmonofont[Scale=0.79]{Menlo}
\usepackage{longtable,booktabs,xcolor}
\definecolor{ink}{HTML}{182C3D}
\definecolor{accent}{HTML}{006963}
\usepackage[unicode,colorlinks=true,linkcolor=accent,urlcolor=accent]{hyperref}
\hypersetup{pdftitle={What a Virtual Clock Must Preserve},pdfauthor={Angel J Santiago}}
\pagestyle{empty}
\setcounter{secnumdepth}{-1}
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}
\setlength{\emergencystretch}{2em}
\renewcommand{\arraystretch}{1.20}
\setlength\LTpre{4pt}
\setlength\LTpost{4pt}
\providecommand{\tightlist}{\setlength{\itemsep}{2pt}\setlength{\parskip}{0pt}}
\makeatletter
\renewcommand\subsection{\@startsection{subsection}{2}{0pt}{-7pt}{6pt}{\color{ink}\fontsize{18}{21}\selectfont\bfseries}}
\renewcommand\subsubsection{\@startsection{subsubsection}{3}{0pt}{-6pt}{3pt}{\color{accent}\fontsize{13.2}{16}\selectfont\bfseries}}
\makeatother
\makeatletter
\g@addto@macro\@verbatim{\fontsize{12.1}{14.4}\selectfont\color{ink}}
\makeatother
\begin{document}
\fontsize{11.95}{16.1}\selectfont
"""

def tex():
    md = SOURCE.read_text()
    article = subprocess.check_output(
        ['pandoc', '-f', 'gfm+tex_math_dollars', '-t', 'latex', '--syntax-highlighting=none', '--wrap=none'],
        text=True, input=md)
    title, subtitle, author, edition, abstract, rest = article.split('\n\n',5)
    title = re.fullmatch(r'\\section\{([^}]+)\}\\label\{[^}]+\}', title)[1]
    rest = re.sub(r'\\href\{[A-Za-z0-9_/.-]+\.md\}\{([^}]+)\}',lambda m:r'\textit{'+m[1]+'}',rest)
    rest = rest.replace(r'\begin{longtable}',r'\fontsize{11.15}{13.3}\selectfont\begin{longtable}')
    rest = re.sub(r'(?m)^\\subsection\{(?!1\. )', lambda m: '\\clearpage\n'+m.group(), rest)
    rest = re.sub(r'(?m)^\\subsubsection\{(?!Scope,)', lambda m:'\\clearpage\n'+m.group(),rest)
    rest = rest.replace(r'\begin{enumerate}',r'\fontsize{10.9}{13.8}\selectfont\begin{enumerate}')
    rest = re.sub(r'\{\[\}([1-9])\{\]\}', lambda m: r'\hyperref[references-and-research-record]{'+m.group()+'}',rest)
    return (PREAMBLE + r'{\color{ink}\fontsize{25}{29}\selectfont\bfseries '+title+r'\par}' + '\n'
            +r'{\color{accent}\fontsize{15}{18}\selectfont '+subtitle+r'\par}'+'\n'
            +r'{\fontsize{11.15}{13.3}\selectfont '+author+r'\par '+edition+r'\par}'+'\n'
            +r'\vspace{3pt}{\color{ink}\fontsize{11.35}{14.2}\selectfont '+abstract+r'\par}'+'\n\n'
            +rest+'\n'+r'\end{document}')

def overlay(page, i):
    width,height = float(page.mediabox.width),float(page.mediabox.height)
    margin = 1.02*72
    stream = BytesIO()
    sheet = Canvas(stream,pagesize=(width,height),invariant=True)
    sheet.setStrokeColor(HexColor('#92b4b5'))
    sheet.setLineWidth(.55)
    y=height-50
    sheet.line(margin,y,width-margin,y)
    sheet.setFont('Helvetica-Bold',8.5)
    sheet.setFillColor(HexColor('#006963'))
    sheet.drawString(margin,y+8,'WHAT A VIRTUAL CLOCK MUST PRESERVE' if i>1 else 'RESEARCH MANUSCRIPT')
    sheet.setFont('Helvetica',8.5)
    sheet.setFillColor(HexColor('#345164'))
    sheet.drawRightString(width-margin,y+8,'Angel J Santiago' if i>1 else 'COMPUTER SCIENCE')
    sheet.drawString(margin,39,'Research edition 49 RC1     /     16 December 2026     /     Awaiting peer review')
    sheet.setFont('Helvetica-Bold',9.5)
    sheet.drawRightString(width-margin,39,str(i))
    sheet.save()
    page.merge_page(PdfReader(stream).pages[0])

def main(out):
    out = out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp/'paper.tex').write_text(tex())
        subprocess.run(['tectonic','--only-cached','--keep-logs','paper.tex'],cwd=tmp, check=True)
        log = (tmp/'paper.log').read_text()
        for line in log.splitlines():
            if re.search(r'Overfull|Missing character|undefined references',line):
                print(line)
        writer = PdfWriter(clone_from=tmp/'paper.pdf')
        print(len(writer.pages),'pages')
        for i,page in enumerate(writer.pages,1):
            overlay(page,i)
        with (out/NAME).open('wb') as f:
            writer.write(f)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    main(parser.parse_args().output)
