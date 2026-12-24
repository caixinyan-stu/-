"""Build a Chinese academic DOCX from the reviewed Markdown manuscript."""
from pathlib import Path
import re
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

root=Path(__file__).resolve().parents[1]
source=root/'胰腺癌类器官PDM30蛋白质组探索性研究_论文.md'
dest=root/'胰腺癌类器官PDM30蛋白质组探索性研究_论文.docx'
doc=Document();sec=doc.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.top_margin=Cm(2.35);sec.bottom_margin=Cm(2.35)
sec.left_margin=Cm(2.5);sec.right_margin=Cm(2.5)
sec.header_distance=Cm(1.2);sec.footer_distance=Cm(1.2)

def style_font(style,size,bold=False):
    style.font.name='Times New Roman';style.font.size=Pt(size);style.font.bold=bold
    rpr=style.element.get_or_add_rPr();fonts=rpr.rFonts
    if fonts is None:
        fonts=OxmlElement('w:rFonts');rpr.insert(0,fonts)
    fonts.set(qn('w:eastAsia'),'SimSun' if not bold else 'SimHei')

normal=doc.styles['Normal'];style_font(normal,10.5)
normal.paragraph_format.line_spacing=1.35
normal.paragraph_format.space_after=Pt(5)
normal.paragraph_format.first_line_indent=Cm(.74)
for name,size in [('Title',16),('Heading 1',13),('Heading 2',11.5)]:
    st=doc.styles[name];style_font(st,size,True)
    st.paragraph_format.space_before=Pt(11);st.paragraph_format.space_after=Pt(6)
    st.paragraph_format.keep_with_next=True
doc.styles['Title'].paragraph_format.first_line_indent=Cm(0)
for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):border.set(qn('w:val'),'nil')

caption=doc.styles.add_style('Paper Caption',WD_STYLE_TYPE.PARAGRAPH)
caption.base_style=normal;style_font(caption,9.5)
caption.paragraph_format.first_line_indent=Cm(0)
caption.paragraph_format.space_before=Pt(6);caption.paragraph_format.space_after=Pt(5)
caption.paragraph_format.keep_with_next=True
reference=doc.styles.add_style('Paper Reference',WD_STYLE_TYPE.PARAGRAPH)
reference.base_style=normal;style_font(reference,9.5)
reference.paragraph_format.first_line_indent=Cm(0)
reference.paragraph_format.left_indent=Cm(.65)
reference.paragraph_format.first_line_indent=Cm(-.65)
reference.paragraph_format.line_spacing=1.15

def text_runs(p,line):
    # Interpret limited Markdown emphasis and links, retaining visible URLs for verification.
    line=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1（\2）',line)
    for idx,part in enumerate(re.split(r'(\*\*[^*]+\*\*)',line)):
        if not part:continue
        run=p.add_run(part[2:-2] if part.startswith('**') and part.endswith('**') else part)
        if part.startswith('**') and part.endswith('**'):run.bold=True

lines=source.read_text(encoding='utf-8').splitlines();i=0;section=''
while i<len(lines):
    line=lines[i].strip();i+=1
    if not line:continue
    if line.startswith('# '):
        p=doc.add_paragraph(style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(line[2:]);continue
    if line.startswith('## '):
        section=line[3:];doc.add_paragraph(section,style='Heading 1');continue
    if line.startswith('### '):doc.add_paragraph(line[4:],style='Heading 2');continue
    if line.startswith('!['):
        m=re.match(r'!\[[^]]*\]\(([^)]+)\)',line)
        if m:
            path=root/m.group(1);assert path.exists(),path
            p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent=Cm(0)
            # Full-page workflow is much taller than the batch plot.
            p.add_run().add_picture(str(path),width=Cm(14.1 if '两篇文献' in path.name else 15.4))
        continue
    if line.startswith('|'):
        rows=[line]
        while i<len(lines) and lines[i].strip().startswith('|'):
            rows.append(lines[i].strip());i+=1
        data=[[c.strip() for c in x.strip('|').split('|')] for x in rows]
        data=[x for x in data if not all(re.fullmatch(r':?-+:?',c or '') for c in x)]
        table=doc.add_table(rows=len(data),cols=len(data[0]));table.alignment=WD_TABLE_ALIGNMENT.CENTER
        table.style='Table Grid';table.autofit=True
        for rid,row in enumerate(data):
            for j,cell in enumerate(row):
                target=table.cell(rid,j);target.text=cell
                target.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                for p in target.paragraphs:
                    p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.space_after=Pt(0)
                    p.paragraph_format.line_spacing=1.05
                    for run in p.runs:run.font.size=Pt(8.5);run.bold=(rid==0)
                if rid==0:
                    tcPr=target._tc.get_or_add_tcPr();shd=OxmlElement('w:shd');shd.set(qn('w:fill'),'E9EFF4');tcPr.append(shd)
        table.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        continue
    style='Paper Reference' if section=='参考文献' else 'Paper Caption' if re.match(r'^\*\*(图|表)\d+',line) else 'Normal'
    p=doc.add_paragraph(style=style)
    if line.startswith('**关键词'):p.paragraph_format.first_line_indent=Cm(0)
    text_runs(p,line)

footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.add_run('胰腺癌类器官蛋白质组探索性分析  ·  第 ')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
footer.add_run(' 页')
doc.core_properties.title='胰腺癌类器官中肿瘤相关蛋白的丙酸氯倍他索响应'
doc.core_properties.subject='组织与类器官质谱蛋白质组探索性整合分析'
doc.save(dest)
print(dest,flush=True)

