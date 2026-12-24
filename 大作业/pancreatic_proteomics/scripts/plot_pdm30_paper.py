from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[1]
source=root/'results/organoid/candidate_comparison/candidate_two_batch_summary_EXPLORATORY.csv'
out=root/'figures/11_pdm30_candidate_changes.png'
d=pd.read_csv(source)
genes=['PLOD2','PIGR','TNS4','P4HA1','SEC11C']
d=d[(d.model=='PDM30') & d.gene.isin(genes)].set_index('gene').loc[genes]
im=Image.new('RGB',(1600,810),'white'); dr=ImageDraw.Draw(im)
font='C:/Windows/Fonts/msyh.ttc'
f=ImageFont.truetype(font,28); bold=ImageFont.truetype(font,31)
dr.text((46,34),'PDM30：CBZ处理后候选蛋白的相对变化',font=bold,fill='#17324D')
dr.text((48,100),'两批中心校正的 log2(CBZ/DMSO)；右侧为倍数及批次1/2肽段数',font=f,fill='#596D7C')
zero=680; scale=270; ys=[205,315,425,535,645]
for i,g in enumerate(genes):
    row=d.loc[g]; v=float(row.mean_centered_log2FC); y=ys[i]
    dr.line((45,y+43,1540,y+43),fill='#D7E1E7',width=2)
    dr.text((55,y),g,font=bold,fill='#17324D')
    dx=int(v*scale)
    dr.rounded_rectangle((min(zero,zero+dx),y+2,max(zero,zero+dx),y+36),radius=5,fill='#168A9B' if v<0 else '#C96339')
    label=f"{row.geometric_mean_fold_change:.3f}x    {int(row.batch1_peptides)}/{int(row.batch2_peptides)}"
    dr.text((1130,y),label,font=f,fill='#223344')
dr.line((zero,172,zero,717),fill='#17324D',width=3)
dr.text((zero-26,737),'1x',font=f,fill='#17324D')
dr.text((50,742),'左：处理后降低',font=f,fill='#168A9B')
dr.text((795,742),'右：处理后升高',font=f,fill='#C96339')
im.save(out,optimize=True)
print(out)
