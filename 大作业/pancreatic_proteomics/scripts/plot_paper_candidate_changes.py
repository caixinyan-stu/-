"""Plot only measured, descriptively supported organoid candidate ratios."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
table=pd.read_csv(root/'results/organoid/candidate_comparison/candidate_two_batch_summary_EXPLORATORY.csv')
selected=[('CRABP2','PDM24'),('ALDH1A1','PDM24'),('TRIM29','PDM24'),('PIGR','PDM24'),
          ('PLOD2','PDM24'),('PLOD2','PDM30'),('PIGR','PDM30'),('P4HA1','PDM30'),('SEC11C','PDM30')]
rows=[]
for gene,model in selected:
    matches=table[(table.gene==gene)&(table.model==model)]
    assert len(matches)==1,(gene,model)
    row=matches.iloc[0]
    assert row.descriptively_supported and row.opposite_to_tissue
    rows.append(row)
data=pd.DataFrame(rows)
assert all(np.isclose(data.geometric_mean_fold_change,2**data.mean_centered_log2FC))
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':10})
fig,ax=plt.subplots(figsize=(10.3,5.8))
y=np.arange(len(data))[::-1]
colors=np.where(data.mean_centered_log2FC>0,'#CC6B41','#258C9D')
ax.barh(y,data.mean_centered_log2FC,color=colors,height=.62)
ax.axvline(0,color='#36464E',linewidth=.9)
threshold=np.log2(1.5)
for x in [-threshold,threshold]:ax.axvline(x,color='#999999',linestyle=':',linewidth=.9)
ax.set_yticks(y,labels=[f'{r.gene}  {r.model}' for r in data.itertuples()])
ax.set_xlim(-2.65,3.15)
ax.set_xlabel('两批平均的中心校正 log2(CBZ / DMSO)')
ax.set_title('组织方向相反的候选蛋白：类器官药后变化',fontsize=13,pad=12)
for yy,r in zip(y,data.itertuples()):
    ax.text(2.10,yy,f'{r.geometric_mean_fold_change:.2f}×  ({r.batch1_peptides}/{r.batch2_peptides}肽)',
            va='center',ha='left',fontsize=9,color='#26373E')
ax.text(2.10,len(data)-.35,'倍数（批1/批2肽）',fontsize=9,color='#56636A')
ax.text(.01,.01,'蓝：药后降低    橙：药后升高    虚线：1.5倍幅度参考线',transform=ax.transAxes,
        fontsize=8.5,color='#56636A')
ax.spines[['top','right','left']].set_visible(False)
ax.grid(axis='x',color='#e6eaec',linewidth=.55)
ax.set_axisbelow(True)
fig.tight_layout()
out=root/'figures'
for ext in ['png','pdf']:fig.savefig(out/f'10_organoid_candidate_drug_changes.{ext}',dpi=220,bbox_inches='tight')
plt.close(fig)
print('Candidate chart saved',flush=True)
