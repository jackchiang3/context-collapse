"""Build version 1.1 figures and PDF from verified CSVs and manuscript.md.
Install requirements-audit.txt, then run python scripts/build_paper.py.
Original figures and PDF are never overwritten.
"""
from pathlib import Path
import csv
import io
import os
import calendar
import functools
from xml.sax.saxutils import escape
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from markdown_it import MarkdownIt
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether, CondPageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.utils import ImageReader

# Fixed release timestamp makes PDF metadata reproducible without hiding the release date.
os.environ.setdefault('SOURCE_DATE_EPOCH',str(calendar.timegm((2026,12,9,0,0,0))))
ROOT=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((ROOT/'results/audit-v1.1/accuracies.csv').open()))
figdir=ROOT/'figures/v1.1';figdir.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
models=['Qwen/Qwen2.5-7B-Instruct','Qwen/Qwen2.5-3B-Instruct','HuggingFaceTB/SmolLM2-1.7B-Instruct']
levels=[0,.1,.25,.5,.75,1]
def accuracy(model,level,condition):
    return 100*float(next(r['accuracy'] for r in rows if r['version']=='6' and r['model']==model and float(r['level'])==level and r['condition']==condition))
for name in ['degradation','recovery']:
    fig,ax=plt.subplots(figsize=(8.2,3.4))
    if name=='degradation':
        series=[(m,'working',label) for m,label in zip(models,['Qwen 7B','Qwen 3B','SmolLM2 1.7B (exploratory)'])]
    else:series=[(models[0],c,label) for c,label in [('working','Working'),('repeat','Repeated working notes'),('audit','Verified audit')]]
    for (m,c,label),style,marker,color in zip(series,['-','--',':'],['o','s','^'],['#176799','#c45d00','#307a49']):
        ax.plot([100*x for x in levels],[accuracy(m,x,c) for x in levels],linestyle=style,marker=marker,color=color,label=label)
    ax.set(xlabel='Nominal working-record contamination (%)',ylabel='Accuracy (%)',ylim=(0,105),xticks=[100*x for x in levels])
    ax.grid(alpha=.2);ax.legend(loc='lower left',frameon=False,fontsize=9)
    fig.tight_layout();fig.savefig(figdir/f'{name}.png',dpi=200,metadata={'Software':'context-collapse build_paper.py / Matplotlib '+matplotlib.__version__});plt.close(fig)

styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='PaperTitle',fontName='Times-Bold',fontSize=19,leading=23,spaceAfter=14,alignment=TA_CENTER))
styles.add(ParagraphStyle(name='PaperBody',fontName='Times-Roman',fontSize=10.5,leading=14,spaceAfter=8))
styles.add(ParagraphStyle(name='PaperHeading',fontName='Times-Bold',fontSize=13,leading=16,spaceBefore=12,spaceAfter=7,keepWithNext=True))
styles.add(ParagraphStyle(name='PaperCaption',fontName='Times-Italic',fontSize=9,leading=11,spaceAfter=9))
styles.add(ParagraphStyle(name='PaperCell',fontName='Times-Roman',fontSize=8.7,leading=11))
styles.add(ParagraphStyle(name='PaperHeadCell',fontName='Times-Bold',fontSize=8.7,leading=11,textColor=colors.HexColor('#17394c')))

def inline(token):
    parts=[]
    for t in token.children or []:
        if t.type=='text':parts.append(escape(t.content))
        elif t.type=='code_inline':parts.append('<font name="Courier">'+escape(t.content)+'</font>')
        elif t.type in ['softbreak','hardbreak']:parts.append(' ' if t.type=='softbreak' else '<br/>')
        elif t.type=='strong_open':parts.append('<b>')
        elif t.type=='strong_close':parts.append('</b>')
        elif t.type=='em_open':parts.append('<i>')
        elif t.type=='em_close':parts.append('</i>')
        elif t.type=='link_open':parts.append('<a href="'+escape(t.attrGet('href'),{'"':'&quot;'})+'" color="#176799">')
        elif t.type=='link_close':parts.append('</a>')
    return ''.join(parts)

def footer(c,doc):
    c.saveState();c.setFont('Times-Roman',8);c.setFillColor(colors.HexColor('#52616a'))
    c.drawString(48,28,'Context Collapse | Preliminary preprint v1.1.0 | CC BY 4.0 | Not peer reviewed')
    c.drawRightString(564,28,str(doc.page));c.restoreState()

md=MarkdownIt().enable('table');tokens=md.parse((ROOT/'manuscript.md').read_text());story=[];i=0
while i<len(tokens):
    token=tokens[i]
    if token.type=='heading_open':
        if tokens[i+1].content.startswith(('4. Results', '5. Results')):story.append(CondPageBreak(295))
        story.append(Paragraph(inline(tokens[i+1]),styles['PaperTitle' if token.tag=='h1' else 'PaperHeading']));i+=3
    elif token.type=='paragraph_open':
        inner=tokens[i+1];images=[x for x in inner.children or [] if x.type=='image']
        if images:
            for im in images:
                image_path=str(ROOT/im.attrGet('src'));width,height=ImageReader(image_path).getSize()
                picture=Image(io.BytesIO(Path(image_path).read_bytes()),width=516,height=516*height/width)
                story.append(KeepTogether([picture,Spacer(1,5),Paragraph(escape(im.content),styles['PaperCaption'])]))
        else:story.append(Paragraph(inline(inner),styles['PaperBody']))
        i+=3
    elif token.type=='table_open':
        table=[];row=[];header=True;i+=1
        while tokens[i].type!='table_close':
            t=tokens[i]
            if t.type=='thead_close':header=False
            if t.type=='tr_open':row=[]
            if t.type=='inline':row.append(Paragraph(inline(t),styles['PaperHeadCell' if header else 'PaperCell']))
            if t.type=='tr_close':table.append(row)
            i+=1
        n=len(table[0]);widths=([225,65,115,111] if 'Model / contrast' in table[0][0].text else [516/n]*n)
        tbl=Table(table,colWidths=widths,repeatRows=1,hAlign='LEFT')
        tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eaf0f4')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#9baeb9')),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#9baeb9'))]))
        story.extend([tbl,Spacer(1,10)]);i+=1
    else:i+=1
path=ROOT/'manuscript/Context_Collapse_Preprint_v1.1.pdf'
doc=SimpleDocTemplate(str(path),invariant=1,pagesize=(612,792),leftMargin=48,rightMargin=48,topMargin=45,bottomMargin=48,title='Context Contamination and Authoritative Recovery in Large Language Models',author='Jack Chiang',subject='Preliminary research preprint, version 1.1.0; CC BY 4.0; not peer reviewed')
doc.build(story,onFirstPage=footer,onLaterPages=footer,canvasmaker=functools.partial(canvas.Canvas,invariant=1))
print('Built',path.relative_to(ROOT))
