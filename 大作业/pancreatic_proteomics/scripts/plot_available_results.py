"""Report measured tissue effects and explicitly provisional organoid matches."""
from pathlib import Path
import json,os
root=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(root/'.matplotlib')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
out=root/'results/organoid/partial_assessment'
fig=root/'figures';fig.mkdir(exist_ok=True)
t=pd.read_csv(root/'results/all_tested_proteins_with_robustness.csv').set_index('gene')
c=t[t.up_candidate|t.down_candidate].copy()
m=pd.read_csv(out/'provisional_candidate_matches_NOT_VALIDATED.csv').set_index('gene')
s=json.loads((out/'provisional_candidate_summary.json').read_text())
assert s['completed_fractions_in_snapshot']==42,'Wait for full available-subset refresh'
c['provisional_search_match']=c.index.isin(m.index)
c['match_status']=np.where(c.provisional_search_match,'UNVALIDATED_SEARCH_MATCH','NO_MATCH_IN_THIS_SCREEN')
c.to_csv(out/'tissue_candidates_with_provisional_evidence.csv',encoding='utf-8-sig')
up=int(c.up_candidate.sum());down=int(c.down_candidate.sum())
mu=int((c.up_candidate&c.provisional_search_match).sum());md=int((c.down_candidate&c.provisional_search_match).sum())
fig1,ax=plt.subplots(figsize=(7,4))
ax.bar(['Tissue-up','Tissue-down'],[mu,md],label='Provisional match (not FDR validated)',color='#3583a8')
ax.bar(['Tissue-up','Tissue-down'],[up-mu,down-md],bottom=[mu,md],label='No match in this screen',color='#d6dce2')
for i,(a,b) in enumerate([(mu,up),(md,down)]):ax.text(i,b+4,f'{a}/{b} provisional',ha='center')
ax.set_ylim(0,340);ax.set_ylabel('Number of tissue candidates');ax.set_title('42-fraction search inventory; NOT quantitative coverage')
ax.legend(fontsize=8);fig1.tight_layout()
for ext in ['png','pdf']:fig1.savefig(fig/f'07_provisional_match_counts.{ext}',dpi=180,bbox_inches='tight')
plt.close(fig1)
chosen=m.sort_values(['matched_fractions','unvalidated_top_rank_matches'],ascending=False).head(20).index
effects=c.loc[chosen].sort_values('logFC')
fig2,ax=plt.subplots(figsize=(8,7));y=np.arange(len(effects))
ax.barh(y,effects.logFC,color=np.where(effects.logFC>0,'#cc5848','#3583a8'))
ax.set_yticks(y,effects.index);ax.axvline(0,color='black',lw=.7)
ax.set_xlabel('TISSUE paired log2FC (not drug response)')
ax.set_title('Tissue effects of 20 provisional organoid-match candidates\nSelected by fraction occurrence; matches not FDR validated',fontsize=11)
fig2.tight_layout()
for ext in ['png','pdf']:fig2.savefig(fig/f'08_tissue_effects_provisional_subset.{ext}',dpi=180,bbox_inches='tight')
plt.close(fig2)
a=pd.read_csv(out/'fraction_availability.csv')
array=np.array([a[a.batch==b].sort_values('fraction').both_unflagged.astype(int).values for b in [1,2]])
fig3,ax=plt.subplots(figsize=(12,2.7));ax.imshow(array,aspect='auto',cmap=matplotlib.colors.ListedColormap(['#d6dce2','#3583a8']),vmin=0,vmax=1)
ax.set_yticks([0,1],['Batch 1 (22/48)','Batch 2 (20/48)']);ax.set_xticks(np.arange(0,48,3),np.arange(1,49,3))
ax.set_xlabel('Fraction number');ax.set_title('Blue: paired files unflagged + XML/header checks passed\nGray: excluded from current subset; not biological replicates',fontsize=10)
fig3.tight_layout()
for ext in ['png','pdf']:fig3.savefig(fig/f'09_fraction_availability.{ext}',dpi=180,bbox_inches='tight')
plt.close(fig3)
lines=['|候选蛋白|组织log2FC|组织FDR|涉及分级数（未验证匹配）|','|---|---:|---:|---:|']
for gene in chosen:
 lines.append(f'|{gene}|{c.loc[gene,"logFC"]:.3f}|{c.loc[gene,"adj.P.Val"]:.2e}|{int(m.loc[gene,"matched_fractions"])}|')
report=f'''# 现有数据分析结果与图表

## 当前结论

组织数据正式分析得到143个升高、273个降低蛋白。类器官目前有42/96个分级进入完整文件子集；42个均通过XML完整解析和RAW元数据访问，但尚未完成全部谱图质控和TMT定量。

本次在全部42分级的搜索结果中，按排名第一、非诱饵、肽段长度≥7、绝对质量误差≤3ppm初筛，并用当前UniProt已审阅人类条目精确映射主要基因名，发现{len(m)}个组织候选的**未经FDR验证的搜索匹配线索**：组织升高候选{mu}/{up}个，降低候选{md}/{down}个。该比例不是可靠蛋白覆盖率，匹配次数不是表达量。

**本次尚未计算药物log2FC、药物FDR或表达逆转名单。没有证据支持将下表中任何蛋白认定为已经发生药物逆转。**

## 目的、数据与方法

目的：确定现有文件能提供哪些可追踪的候选线索，避免在受损数据上推断。组织正式模型使用64位患者配对差值、limma稳健经验贝叶斯、BH校正，FDR<0.05且|log2FC|≥1；详见主报告。类器官两批分别保留22和20分级；使用对应pepXML搜索候选作审计性初筛，尚无蛋白层FDR和共享肽段归属验证。因此不对这个临时交集作正式通路富集，也不将其视为蛋白可靠鉴定集合。

## 图1：组织正式差异分析

![配对组织火山图](figures/03_volcano.png)

原始11662条目中7997通过配对覆盖筛选，143升高、273降低。以上为本次实际计算，不是引用原文蛋白数量。

## 图2：组织候选中的初步类器官匹配

![初步匹配数](figures/07_provisional_match_counts.png)

灰色表示此次初筛没有对应匹配，不表示类器官不表达。未使用完整分级、当前条目映射缺漏和鉴定歧义均会影响结果。

## 图3：部分匹配候选的组织效应

![候选的组织效应](figures/08_tissue_effects_provisional_subset.png)

按初筛涉及分级数选20个展示，分级数仅表示搜索记录出现范围，不是生物学重复或可信度概率。横轴全部是组织效应，不是药物效应。候选表如下。

{chr(10).join(lines)}

## 图4：现有分级分布

![可用分级分布](figures/09_fraction_availability.png)

缺失分级覆盖不同肽段，不能当作随机缺失重复。两批交集和各蛋白支持肽段仍需在可靠FDR过滤后检查。

## 图5：组织通路（正式结果的探索性解释）

![组织Reactome富集](figures/06_reactome_ora.png)

组织升高集合有38条、降低集合有41条Reactome通路FDR<0.05。背景为5622个实际受检且有注释蛋白；升高信号集中于细胞外基质和胶原，可能反映间质组成，不能直接推为癌细胞依赖。

## 类器官功能证据：原文报告，不是本次原始再分析

补充图S6F报告PDM30经7天CBZ后Ki-67读数变化；S7E为0.5μM CBZ、24小时下线粒体膜电位观察，不能机械匹配20μM的蛋白组。原文还有MIP面积药效读数。没有取得匹配逐孔死亡率，故不报告杀伤百分比，不将临床表Dead当类器官死亡。来源：[原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11269815/)，本地补充材料provenance/organoid_resources/mmc1.pdf。

## 目前能够与不能够下的结论

能够：组织差异结果可靠性检查已完成；现有子集包含一批组织候选的搜索匹配线索，值得继续鉴定过滤与定量。

不能：目前不能确定可靠的类器官候选覆盖率、药物升降、方向逆转或候选导致死亡。仍须完成目标诱饵竞争、蛋白FDR/归组、TMT报告离子提取校正及模型内比较。

完整初筛数据：[候选初筛表](results/organoid/partial_assessment/provisional_candidate_matches_NOT_VALIDATED.csv)；合并组织证据：[候选组织统计与初筛标记](results/organoid/partial_assessment/tissue_candidates_with_provisional_evidence.csv)。重现脚本：scripts/preview_candidate_matches.py与scripts/plot_available_results.py。
'''
(root/'现有数据_初步分析与图表.md').write_text(report,encoding='utf-8')
print(json.dumps({'fractions':42,'provisional_matches':len(m),'up_matches':mu,'down_matches':md,'new_figures':3,'drug_reversal':'NOT_COMPUTED'}))
