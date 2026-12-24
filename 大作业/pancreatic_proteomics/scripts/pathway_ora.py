"""Exploratory Reactome over-representation, with assayed/annotated background."""
from pathlib import Path
from zipfile import ZipFile
import json
import numpy as np
import pandas as pd
from scipy.stats import hypergeom
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from summarize_tissue import bh

root=Path(__file__).resolve().parents[1]
out=root/'results'
table=pd.read_csv(out/'all_tested_proteins_with_robustness.csv',index_col=0)
pathways=[]
with ZipFile(root/'provenance'/'ReactomePathways.gmt.zip') as z:
    for line in z.read('ReactomePathways.gmt').decode('utf-8-sig').splitlines():
        fields=line.split('\t')
        if len(fields)>2 and fields[1].startswith('R-HSA-'):
            pathways.append((fields[0],fields[1],set(fields[2:])))
annotated=set().union(*(genes for _,_,genes in pathways))
background=set(table.index)&annotated
tested_sets=[(name,pid,genes&background) for name,pid,genes in pathways if 10<=len(genes&background)<=500]
summary={'background':'primary-tested proteins with Reactome human annotation',
         'background_size':len(background),'primary_tested':len(table),
         'human_pathways_tested_per_direction':len(tested_sets),
         'pathway_size_limits':[10,500], 'test':'one-sided hypergeometric over-representation',
         'adjustment':'BH across all eligible human pathways, separately in each direction',
         'scope':'exploratory, added after primary differential analysis; not independent validation'}
tables={}
for direction,column in [('up','up_candidate'),('down','down_candidate')]:
    selected=set(table.index[table[column]])&background
    rows=[]
    for name,pid,genes in tested_sets:
        overlap=selected&genes
        p=hypergeom.sf(len(overlap)-1,len(background),len(genes),len(selected))
        expected=len(selected)*len(genes)/len(background)
        rows.append({'pathway':name,'reactome_id':pid,'overlap_count':len(overlap),
                     'pathway_size_in_background':len(genes),'selected_annotated':len(selected),
                     'background_size':len(background),'fold_enrichment':len(overlap)/expected,
                     'pvalue':p,'overlap_genes':';'.join(sorted(overlap))})
    result=pd.DataFrame(rows)
    result['FDR']=bh(result.pvalue)
    result=result.sort_values(['FDR','pvalue'])
    result.to_csv(out/f'reactome_ora_{direction}.csv',index=False,encoding='utf-8-sig')
    tables[direction]=result
    summary[f'{direction}_annotated_candidates']=len(selected)
    summary[f'{direction}_significant_pathways']=int((result.FDR<.05).sum())
fig,axes=plt.subplots(1,2,figsize=(14,6))
for ax,direction,color in zip(axes,['up','down'],['#ce5146','#3b82b6']):
    top=tables[direction].query('FDR < .05').head(10).iloc[::-1]
    if len(top):
        labels=[s if len(s)<=44 else s[:41]+'...' for s in top.pathway]
        ax.barh(labels,-np.log10(top.FDR.clip(lower=1e-300)),color=color)
    else:
        ax.text(.5,.5,'No pathways at FDR < 0.05',ha='center',transform=ax.transAxes)
    ax.set_title(f'{direction.capitalize()}regulated protein set')
    ax.set_xlabel('-log10(BH FDR)')
    ax.spines[['top','right']].set_visible(False)
fig.tight_layout()
for ext in ['png','pdf']:
    fig.savefig(root/'figures'/f'06_reactome_ora.{ext}',dpi=180,bbox_inches='tight')
plt.close(fig)
(out/'pathway_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
lines=['# Reactome通路富集：探索性补充分析','',
       f'以主分析通过检验且有Reactome人类通路注释的{len(background):,}个蛋白为背景。上调/下调候选分别有{summary["up_annotated_candidates"]}/{summary["down_annotated_candidates"]}个可映射到背景。',
       f'分别进行单侧超几何过度代表检验，每个方向统一对全部{len(tested_sets):,}条符合条件的人类通路做BH校正；背景内成员数限制为10–500。没有使用全基因组作为背景。',
       '','该补充分析在首轮差异结果后加入，属于探索性解释。通路重叠会产生相关条目；不能由富集直接推断通路被激活、抑制或证明治疗靶点。','']
for direction,title in [('up','升高候选'),('down','降低候选')]:
    lines += [f'## {title}', '',f'FDR<0.05的通路数：{summary[direction+"_significant_pathways"]}。','',
              '|通路|命中数|背景内通路成员|富集倍数|BH FDR|','|---|---:|---:|---:|---:|']
    for _,row in tables[direction].query('FDR < .05').head(10).iterrows():
        lines.append(f'|{row.pathway}|{row.overlap_count}|{row.pathway_size_in_background}|{row.fold_enrichment:.2f}|{row.FDR:.2e}|')
    lines.append('')
lines += ['来源：Reactome官方人类通路GMT快照，下载时间、URL及SHA256保存在 provenance/annotation_download_manifest.json。',
          'https://reactome.org/download/current/ReactomePathways.gmt.zip','',
          '![Reactome通路富集](figures/06_reactome_ora.png)']
(root/'Reactome_探索性通路分析.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(summary,indent=2))
print(tables['up'][['pathway','FDR']].head(5).to_string(index=False))
print(tables['down'][['pathway','FDR']].head(5).to_string(index=False))
