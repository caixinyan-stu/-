"""Generate the final Chinese academic PDF directly from the reviewed manuscript."""
from pathlib import Path
import re,html
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER,TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,KeepTogether

root=Path(__file__).resolve().parents[1]
source=root/'胰腺癌类器官PDM30蛋白质组探索性研究_论文.md'
dest=root/'胰腺癌类器官PDM30蛋白质组探索性研究_论文.pdf'
pdfmetrics.registerFont(TTFont('NotoSC',r'C:\Windows\Fonts\NotoSansSC-VF.ttf'))
pdfmetrics.registerFont(TTFont('NotoSCBold',r'C:\Windows\Fonts\simhei.ttf'))
pdfmetrics.registerFontFamily('NotoSC',normal='NotoSC',bold='NotoSCBold',italic='NotoSC',boldItalic='NotoSCBold')

styles={
 'title':ParagraphStyle('TitleCN',fontName='NotoSCBold',fontSize=16.5,leading=24,alignment=TA_CENTER,spaceAfter=16,wordWrap='CJK'),
 'h1':ParagraphStyle('H1CN',fontName='NotoSCBold',fontSize=13,leading=19,spaceBefore=15,spaceAfter=7,wordWrap='CJK',keepWithNext=True),
 'h2':ParagraphStyle('H2CN',fontName='NotoSCBold',fontSize=11.5,leading=17,spaceBefore=11,spaceAfter=5,wordWrap='CJK',keepWithNext=True),
 'body':ParagraphStyle('BodyCN',fontName='NotoSC',fontSize=10.25,leading=16.8,alignment=TA_JUSTIFY,spaceAfter=7,firstLineIndent=2*10.25,wordWrap='CJK'),
 'caption':ParagraphStyle('CaptionCN',fontName='NotoSC',fontSize=9.4,leading=14.5,spaceBefore=7,spaceAfter=6,wordWrap='CJK',keepWithNext=True),
 'ref':ParagraphStyle('RefCN',fontName='NotoSC',fontSize=9.2,leading=14.4,spaceAfter=5,leftIndent=14,firstLineIndent=-14,wordWrap='CJK'),
 'cell':ParagraphStyle('CellCN',fontName='NotoSC',fontSize=8.3,leading=12,wordWrap='CJK'),
 'cellhead':ParagraphStyle('CellHeadCN',fontName='NotoSCBold',fontSize=8.3,leading=12,wordWrap='CJK'),
}
def inline(text):
    text=html.escape(text)
    text=re.sub(r'\[([^]]+)\]\(([^)]+)\)',lambda m:f'<link href="{m.group(2)}" color="#215b85">{m.group(1)}</link>',text)
    text=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',text)
    text=re.sub(r'`([^`]+)`',r'<font color="#444444">\1</font>',text)
    return text

story=[];lines=source.read_text(encoding='utf-8').splitlines();i=0;section=''
while i<len(lines):
    line=lines[i].strip();i+=1
    if not line:continue
    if line.startswith('# '):story.append(Paragraph(inline(line[2:]),styles['title']));continue
    if line.startswith('## '):section=line[3:];story.append(Paragraph(inline(section),styles['h1']));continue
    if line.startswith('### '):story.append(Paragraph(inline(line[4:]),styles['h2']));continue
    if line.startswith('!['):
        m=re.match(r'!\[[^]]*\]\(([^)]+)\)',line)
        path=root/m.group(1);assert path.exists(),path
        from PIL import Image as PILImage
        with PILImage.open(path) as im: w,h=im.size
        target=(13.4 if '两篇文献' in path.name else 15.2)*cm
        image=Image(str(path),width=target,height=target*h/w)
        image.hAlign='CENTER'
        story.append(image);story.append(Spacer(1,8));continue
    if line.startswith('|'):
        rows=[line]
        while i<len(lines) and lines[i].strip().startswith('|'):rows.append(lines[i].strip());i+=1
        cells=[[c.strip() for c in x.strip('|').split('|')] for x in rows]
        cells=[x for x in cells if not all(re.fullmatch(r':?-+:?',c or '') for c in x)]
        data=[[Paragraph(inline(c),styles['cellhead' if rid==0 else 'cell']) for c in row] for rid,row in enumerate(cells)]
        widths=([2.45,2.1,2.35,2.15,3.0,2.7] if len(data[0])==6 else
                [2.45,2.25,2.25,3.7,3.8] if len(data[0])==5 else [3.2,2.0,9.25])
        table=Table(data,colWidths=[v*cm for v in widths],repeatRows=1,hAlign='CENTER')
        table.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8EDF1')),
            ('GRID',(0,0),(-1,-1),.35,colors.HexColor('#AAB4BA')),
            ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
            ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
            ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        story.extend([table,Spacer(1,7)]);continue
    sty='ref' if section=='参考文献' else 'caption' if re.match(r'^\*\*(图|表)\d+',line) else 'body'
    story.append(Paragraph(inline(line),styles[sty]))

def footer(canvas,doc):
    canvas.saveState();canvas.setFont('NotoSC',8.3);canvas.setFillColor(colors.HexColor('#667078'))
    canvas.drawCentredString(A4[0]/2,1.45*cm,f'胰腺癌类器官蛋白质组探索性分析  |  第 {doc.page} 页')
    canvas.restoreState()

doc=SimpleDocTemplate(str(dest),pagesize=A4,leftMargin=2.4*cm,rightMargin=2.4*cm,
 topMargin=2.1*cm,bottomMargin=2.15*cm,title='胰腺癌类器官中肿瘤相关蛋白的丙酸氯倍他索响应',author='')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(dest,flush=True)

