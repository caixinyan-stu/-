"""Draw a shareable overview of the analyses actually executed."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

root=Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'pdf.fonttype':42})
fig=plt.figure(figsize=(15,17),facecolor='white')
ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
ax.text(.5,.97,'两篇文献的蛋白质组分析流程',ha='center',va='center',fontsize=24,weight='bold',color='#202b30')
ax.text(.5,.942,'组织候选发现 → 类器官药物响应 → 生长与增殖证据解释',ha='center',fontsize=13,color='#536069')
def box(x,y,w,h,text,color='#e8f4f3',edge='#38857f',size=11):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.006,rounding_size=0.006',facecolor=color,edgecolor=edge,linewidth=1.1))
    ax.text(x,y,text,ha='center',va='center',fontsize=size,linespacing=1.5,color='#202b30')
def arrow(x1,y1,x2,y2):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=12,color='#64727a',linewidth=1.2))
left=[
('第一篇：组织蛋白组\nCell 2021 / CPTAC',.887),
('输入：作者已处理log2蛋白丰度矩阵＋临床表\n核查样本身份，选64对PDAC与癌旁组织',.806),
('不重复log转换；差异检验不填补缺失\n癌组织－癌旁的配对差值；至少45/64对完整',.725),
('7997个蛋白进入limma配对差值模型\nBH FDR＜0.05，且 |log2FC| ≥ 1',.644),
('组织候选416个\n143个升高＋273个降低',.563),
('补充：80%覆盖、Wilcoxon、1000次bootstrap\n11对高细胞含量分析；Reactome富集',.482)]
right=[
('第二篇：类器官蛋白组\niScience 2024 / PXD031663',.887),
('本地RAW＋pepXML＋TMT通道表\n排除受损输入，保留42个配对分级（22＋20）',.806),
('RAW转mzML并检查约146万张MS2\n扫描竞争、歧义排除与探索性PSM q ≤ 0.01',.725),
('恢复全部共享肽映射；候选严格层归属\n提取报告峰：5 ppm主分析，10 ppm敏感性',.644),
('同系同批：7天CBZ_20 / 7天DMSO\n肽段比值→背景中位数校正→基因汇总',.563),
('146候选有严格层定量肽；126可比较两批\n两批多肽支持＋方向及参数敏感性检查',.482)]
for x,nodes,color,edge in [(.255,left,'#eaf4f1','#43877b'),(.745,right,'#edf2fb','#597ca7')]:
    for i,(text,y) in enumerate(nodes):
        box(x,y,.435,.063,text,color,edge)
        if i:arrow(x,nodes[i-1][1]-.033,x,y+.034)
arrow(.255,.448,.5,.416);arrow(.745,.448,.5,.416)
box(.5,.389,.79,.055,'按基因汇合：保留各研究内部变化方向，不拼接绝对丰度\n组织：癌 / 癌旁；类器官：CBZ / DMSO',size=12)
arrow(.5,.36,.5,.341)
box(.5,.308,.79,.058,'描述性方向支持：80个不同候选（124条候选×模型记录）\n与组织方向相反：36个不同候选（44条记录）',size=12)
arrow(.5,.277,.5,.257)
box(.5,.225,.79,.058,'增加1.5倍幅度筛选：方向相反记录PDM24有10条、PDM30有7条\n结合文献MIP面积与Ki67证据，解释生长 / 增殖关联',size=12)
arrow(.5,.194,.5,.175)
box(.5,.143,.79,.058,'输出：候选变化表、批次一致性图、方法与结果Markdown报告\n优先验证两批一致、多肽支持且变化较大的候选',size=12)
ax.text(.5,.083,'分析边界：类器官为探索性比值，蛋白层FDR未验证；文献功能数据未作逐孔再分析。',ha='center',fontsize=10,color='#6a4c48')
ax.text(.5,.060,'健康正常胰腺尚未独立完成组间比较；方向相反不等于恢复正常表达或证明药效因果。',ha='center',fontsize=10,color='#6a4c48')
dest=root/'figures';dest.mkdir(exist_ok=True)
for ext in ['png','pdf']:fig.savefig(dest/f'两篇文献_分析总流程.{ext}',dpi=180,facecolor='white')
plt.close(fig)
print('Saved PNG and PDF workflow.',flush=True)
