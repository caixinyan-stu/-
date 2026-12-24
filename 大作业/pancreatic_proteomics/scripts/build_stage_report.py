"""Build a native Word working report from verified stage results (not final thesis)."""
from pathlib import Path
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT=Path(__file__).resolve().parents[1]
doc=Document()
section=doc.sections[0]
section.page_width=Inches(8.5);section.page_height=Inches(11)
section.top_margin=section.bottom_margin=section.left_margin=section.right_margin=Inches(1)
for name in ['Normal','Title','Heading 1','Heading 2','Caption','List Bullet']:
    style=doc.styles[name]
    style.font.name='Times New Roman'
    style.font.color.rgb=RGBColor(0,0,0)
    style.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'SimSun')
    style.font.size=Pt(12 if name not in ['Title','Heading 1','Heading 2','Caption'] else {'Title':18,'Heading 1':15,'Heading 2':13,'Caption':10}[name])
    style.paragraph_format.line_spacing=1.1
    style.paragraph_format.space_after=Pt(6)
for name in ['Heading 1','Heading 2']:
    doc.styles[name].paragraph_format.space_before=Pt(12)
    doc.styles[name].paragraph_format.keep_with_next=True
doc.styles['Normal'].paragraph_format.widow_control=True
for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):
    border.set(qn('w:val'),'nil')
footer=section.footer.paragraphs[0]
footer.add_run('组织蛋白组阶段工作报告  ')
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)

def hyperlink(p,text,url):
    rel=p.part.relate_to(url,RT.HYPERLINK,is_external=True)
    el=OxmlElement('w:hyperlink');el.set(qn('r:id'),rel)
    r=OxmlElement('w:r');pr=OxmlElement('w:rPr')
    col=OxmlElement('w:color');col.set(qn('w:val'),'205A85');pr.append(col)
    r.append(pr);t=OxmlElement('w:t');t.text=text;r.append(t);el.append(r);p._p.append(el)

def text_runs(p,text):
    parts=re.split(r'(https?://[^\s，。；）]+)',text)
    for part in parts:
        if part.startswith('http'):hyperlink(p,part,part)
        else:
            for i,s in enumerate(part.split('**')):
                r=p.add_run(s);r.bold=bool(i%2)

def table(lines):
    rows=[[c.strip() for c in line.strip('|').split('|')] for line in lines]
    rows=[r for r in rows if not all(re.fullmatch(r'[-:]+',c) for c in r)]
    t=doc.add_table(rows=1,cols=len(rows[0]));t.style='Table Grid'
    t.autofit=False
    widths=([.8,.8,.9,.7,1,1.3] if len(rows[0])==6 else [3,.6,.8,.7,.8])
    widths=[w*6.5/sum(widths) for w in widths]
    for j,w in enumerate(widths):t.columns[j].width=Inches(w)
    for i,values in enumerate(rows):
        cells=t.rows[0].cells if i==0 else t.add_row().cells
        for j,value in enumerate(values):
            cells[j].text=value;cells[j].width=Inches(widths[j])
            for p in cells[j].paragraphs:
                p.paragraph_format.space_after=Pt(4)
                for r in p.runs:r.font.size=Pt(9.5);r.bold=(i==0)
        if i==0:
            header=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(header)
            for cell in cells:
                shd=OxmlElement('w:shd');shd.set(qn('w:fill'),'E7EDF2');cell._tc.get_or_add_tcPr().append(shd)

def parse(md):
    lines=md.splitlines();i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('|'):
            block=[]
            while i<len(lines) and lines[i].startswith('|'):block.append(lines[i]);i+=1
            table(block);continue
        image=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',line)
        if image:
            p=doc.add_paragraph(image[1],style='Caption');p.paragraph_format.keep_with_next=True
            doc.add_picture(str(ROOT/image[2]),width=Inches(6.3))
        elif line.startswith('# '):
            doc.add_paragraph(line[2:],style='Title')
        elif line.startswith('## '):doc.add_paragraph(line[3:],style='Heading 1')
        elif line.startswith('- '):text_runs(doc.add_paragraph(style='List Bullet'),line[2:])
        else:text_runs(doc.add_paragraph(),line)
        i+=1

md=(ROOT/'组织蛋白组_阶段报告.md').read_text(encoding='utf-8')
md=md.replace('本阶段尚未完成通路富集、独立正常组织确认、类器官定量、最终课程论文/PPT。','探索性通路结果见另附Reactome报告。本阶段尚未完成独立正常组织确认、类器官定量、最终课程论文/PPT。')
(ROOT/'组织蛋白组_阶段报告.md').write_text(md,encoding='utf-8')
md=md.replace('数据为 Cao 等 Cell 2021 胰腺癌研究经 LinkedOmics 公开的 LC-MS/MS 基因层面蛋白丰度矩阵。','数据为 Cao 等 Cell 2021 胰腺癌研究经 LinkedOmics 公开的 LC-MS/MS 基因层面蛋白丰度矩阵（原文：https://pmc.ncbi.nlm.nih.gov/articles/PMC8654574/ ；数据：https://linkedomics.org/data_download/CPTAC-PDAC/ ）。')
md=md.replace('该丰度输出的尺度解释另见所存来源。','该丰度输出的尺度解释见 https://fragpipe.nesvilab.org/docs/tutorial_fragpipe_outputs.html 。')
md=md.replace('limma 截距模型对配对差值进行 robust empirical Bayes','limma（方法：https://doi.org/10.1093/nar/gkv007 ）截距模型对配对差值进行 robust empirical Bayes')
parse(md)
parse((ROOT/'Reactome_探索性通路分析.md').read_text(encoding='utf-8'))
doc.core_properties.title='胰腺癌组织蛋白组阶段工作报告'
doc.core_properties.subject='64对PDAC与癌旁蛋白组；非四组研究终稿'
doc.core_properties.author='课程项目（Codex辅助分析）'
path=ROOT/'组织蛋白组_阶段工作报告.docx'
doc.save(path)
print(path)
