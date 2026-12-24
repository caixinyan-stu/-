from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

root=Path(__file__).resolve().parents[1]
out=root/'figures/12_pdm30_analysis_flow.png'
im=Image.new('RGB',(1650,560),'white');d=ImageDraw.Draw(im)
f='C:/Windows/Fonts/msyh.ttc'; title=ImageFont.truetype(f,34); body=ImageFont.truetype(f,24); big=ImageFont.truetype(f,30)
d.text((43,25),'两套数据分别比较，再以组织候选限定PDM30分析',font=title,fill='#17324D')
items=[('组织配对','64对PDAC/癌旁'),('组织差异','416个候选'),('质谱审计','42个可用分级'),('PDM30比较','126个可比较'),('方向支持','59个候选'),('优先核查','19个方向相反')]
for i,(a,b) in enumerate(items):
    x=30+i*270;y=155
    d.rounded_rectangle((x,y,x+236,y+225),radius=14,fill='#E9F5F6' if i>1 else '#E8EDF1',outline='#BCD0D8',width=2)
    d.text((x+17,y+31),a,font=big,fill='#17324D')
    d.text((x+17,y+114),b,font=body,fill='#223344')
    if i<5:d.text((x+238,y+95),'→',font=big,fill='#168A9B')
d.text((42,435),'组织对照为癌旁；42个分级是技术组分；“方向相反”仅用于探索性排序。',font=body,fill='#596D7C')
im.save(out,optimize=True)
print(out)
