"""Bootstrap patient pairs, validate statistics, and create an interim tissue report."""
from pathlib import Path
import base64
import html
import json
import math
import platform
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import PCA
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results'
FIG = ROOT/'figures'
FIG.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans', 'axes.spines.top':False,
                     'axes.spines.right':False, 'savefig.dpi':180, 'font.size':10})

def bh(values):
    p = np.asarray(values, dtype=float)
    order = np.argsort(p)
    q = np.minimum.accumulate((p[order]*len(p)/np.arange(1,len(p)+1))[::-1])[::-1]
    result = np.empty_like(p)
    result[order] = np.minimum(q,1)
    return result

def savefig(name):
    plt.savefig(FIG/f'{name}.png',bbox_inches='tight')
    plt.savefig(FIG/f'{name}.pdf',bbox_inches='tight')
    plt.close()

def main():
    audit = json.loads((OUT/'input_audit.json').read_text(encoding='utf-8'))
    tab = pd.read_csv(OUT/'limma_primary.csv').set_index('gene')
    strict = pd.read_csv(OUT/'limma_coverage80.csv').set_index('gene')
    high = pd.read_csv(OUT/'limma_high_cellularity.csv').set_index('gene')
    differences = pd.read_csv(OUT/'paired_differences.csv',index_col=0)
    x = differences.loc[tab.index].to_numpy(dtype=float)
    valid = np.isfinite(x).astype(float)
    # Zero is only an accumulator identity; the matching denominator excludes
    # missing pairs. No missing protein value is imputed into an inference model.
    x0 = np.nan_to_num(x,nan=0)
    rng = np.random.default_rng(20261221)
    weights = rng.multinomial(x.shape[1],np.full(x.shape[1],1/x.shape[1]),size=1000)
    bootstrap = np.full((len(tab),1000),np.nan)
    for start in range(0,1000,100):
        w = weights[start:start+100].T
        denominator = valid @ w
        np.divide(x0 @ w,denominator,out=bootstrap[:,start:start+100],where=denominator>0)
    assert np.isfinite(bootstrap).all()
    tab['bootstrap_ci_low'] = np.quantile(bootstrap,.025,axis=1)
    tab['bootstrap_ci_high'] = np.quantile(bootstrap,.975,axis=1)
    tab['bootstrap_fraction_mean_gt0'] = (bootstrap>0).mean(axis=1)
    tab['bootstrap_fraction_mean_ge1'] = (bootstrap>=1).mean(axis=1)
    scipy_t = stats.ttest_1samp(x,0,axis=1,nan_policy='omit')
    assert np.allclose(scipy_t.pvalue,tab.ordinary_t_pvalue,rtol=1e-8,atol=1e-12)
    assert np.max(np.abs(np.nanmean(x,axis=1)-tab.logFC.to_numpy())) < 1e-10
    wp = np.array([stats.wilcoxon(row[np.isfinite(row)],method='approx').pvalue for row in x])
    tab['wilcoxon_p'] = wp
    tab['wilcoxon_BH'] = bh(wp)
    for prefix, other in [('coverage80',strict),('high_cellularity',high)]:
        tab[f'{prefix}_log2FC'] = other.logFC.reindex(tab.index)
        tab[f'{prefix}_FDR'] = other['adj.P.Val'].reindex(tab.index)
        tab[f'{prefix}_complete_pairs'] = other.complete_pairs.reindex(tab.index)
        tab[f'{prefix}_up_candidate'] = other.up_candidate.reindex(tab.index).astype('boolean')
    tab['stability_supported_up'] = (tab.up_candidate & tab.coverage80_up_candidate.fillna(False)
                                      & (tab.bootstrap_ci_low>0) & (tab.wilcoxon_BH<.05))
    tab['high_cellularity_direction_supported'] = tab.high_cellularity_log2FC>0
    tab.sort_values(['logFC'],ascending=False).to_csv(OUT/'all_tested_proteins_with_robustness.csv',encoding='utf-8-sig')
    candidates = tab[tab.up_candidate].sort_values('logFC',ascending=False)
    candidates.to_csv(OUT/'up_candidates_143.csv',encoding='utf-8-sig')
    tab[tab.down_candidate].sort_values('logFC').to_csv(OUT/'down_candidates_273.csv',encoding='utf-8-sig')
    sensitivity=[]
    for threshold in [0.585,1,1.5]:
        for name, result in [('primary',tab),('coverage80',strict),('high_cellularity',high)]:
            sensitivity.append({'analysis':name,'absolute_log2FC_threshold':threshold,'tested_proteins':len(result),
                                'up':int(((result['adj.P.Val']<.05)&(result.logFC>=threshold)).sum()),
                                'down':int(((result['adj.P.Val']<.05)&(result.logFC<=-threshold)).sum())})
    pd.DataFrame(sensitivity).to_csv(OUT/'threshold_sensitivity.csv',index=False)
    summary = {'status':'interim_tissue_only', 'paired_patients':64, 'tested_proteins':len(tab),
               'up_candidates':len(candidates),'down_candidates':int(tab.down_candidate.sum()),
               'strict_coverage_up':int(strict.up_candidate.sum()),
               'primary_up_surviving_coverage80':int((candidates.coverage80_up_candidate==True).sum()),
               'primary_up_wilcoxon_FDR_lt05':int((candidates.wilcoxon_BH<.05).sum()),
               'primary_up_bootstrap_lower_gt0':int((candidates.bootstrap_ci_low>0).sum()),
               'primary_up_bootstrap_lower_ge1':int((candidates.bootstrap_ci_low>=1).sum()),
               'primary_up_high_cellularity_positive':int((candidates.high_cellularity_log2FC>0).sum()),
               'primary_up_high_cellularity_tested':int(candidates.high_cellularity_log2FC.notna().sum()),
               'primary_up_high_cellularity_up':int((candidates.high_cellularity_up_candidate==True).sum()),
               'high_cellularity_patients':audit['high_cellularity_pairs'], 'bootstrap_iterations':1000,
               'bootstrap_seed':20261221,'max_mean_effect_error':float(np.max(np.abs(np.nanmean(x,axis=1)-tab.logFC.to_numpy()))),
               'python':platform.python_version(),'scipy':__import__('scipy').__version__,
               'sklearn':__import__('sklearn').__version__,'matplotlib':matplotlib.__version__}

    # QC: actual paired samples, with descriptive (not inferential) plots.
    qc=pd.read_csv(OUT/'sample_qc.csv')
    fig,axs=plt.subplots(1,2,figsize=(10,4))
    for group,color in [('Adjacent','#3b82b6'),('PDAC','#ce5146')]:
        q=qc[qc.group==group]
        axs[0].hist(q.missing_fraction,bins=15,alpha=.6,label=group,color=color)
        axs[1].scatter(q.median_log2_abundance,q.observed_proteins,s=22,alpha=.75,label=group,color=color)
    axs[0].set(xlabel='Fraction missing per sample',ylabel='Sample count')
    axs[1].set(xlabel='Median log2 abundance',ylabel='Observed proteins')
    axs[0].legend(); axs[1].legend(); fig.tight_layout();savefig('01_sample_qc')
    data=ROOT.parent/'LCMS_蛋白组数据'/'01_02_非肿瘤对照与胰腺癌组织_CPTAC'
    tumor=pd.read_csv(data/'proteomics_gene_level_MD_abundance_tumor.tsv',sep='\t',index_col=0)
    normal=pd.read_csv(data/'proteomics_gene_level_MD_abundance_normal.tsv',sep='\t',index_col=0)
    ids=differences.columns.tolist()
    matrix=pd.concat([normal[ids],tumor[ids]],axis=1)
    matrix=matrix.loc[matrix.notna().mean(axis=1)>=.8]
    # Median imputation for PCA visualization ONLY. Inference used observed pairs only.
    imputed=matrix.T.fillna(matrix.median(axis=1))
    pca=PCA(n_components=2,svd_solver='full')
    coords=pca.fit_transform(imputed)
    summary['pca_proteins']=len(matrix)
    summary['pca_explained_variance']=pca.explained_variance_ratio_.tolist()
    pd.DataFrame({'patient':ids*2,'group':['Adjacent']*64+['PDAC']*64,
                  'PC1':coords[:,0],'PC2':coords[:,1]}).to_csv(OUT/'pca_coordinates.csv',index=False)
    plt.figure(figsize=(7,5))
    for i in range(64): plt.plot(coords[[i,i+64],0],coords[[i,i+64],1],c='gray',lw=.4,alpha=.3)
    for sl,label,color in [(slice(0,64),'Adjacent','#3b82b6'),(slice(64,None),'PDAC','#ce5146')]:
        plt.scatter(coords[sl,0],coords[sl,1],label=label,c=color,s=22,alpha=.8)
    plt.xlabel(f'PC1 ({pca.explained_variance_ratio_[0]:.1%})');plt.ylabel(f'PC2 ({pca.explained_variance_ratio_[1]:.1%})')
    plt.title('Paired tissues: PCA (visualization only)');plt.legend();savefig('02_pca')
    plt.figure(figsize=(8,6))
    colors=np.where(tab.up_candidate,'#ce5146',np.where(tab.down_candidate,'#3b82b6','#aaaaaa'))
    plt.scatter(tab.logFC,-np.log10(tab['adj.P.Val'].clip(lower=1e-300)),c=colors,s=9,alpha=.6)
    plt.axvline(1,ls='--',c='black',lw=.8);plt.axvline(-1,ls='--',c='black',lw=.8)
    plt.axhline(-np.log10(.05),ls='--',c='black',lw=.8)
    for gene in ['S100P','SFN','MDK','LAMC2','THBS2','CYP3A5','MET']:
        row=tab.loc[gene];plt.annotate(gene,(row.logFC,-np.log10(row['adj.P.Val'])),fontsize=8,xytext=(3,3),textcoords='offset points')
    plt.xlabel('Mean paired log2 fold change (PDAC - adjacent)');plt.ylabel('-log10(BH FDR)')
    plt.title('64 paired patients; limma robust empirical Bayes');savefig('03_volcano')
    show=candidates.head(20).iloc[::-1]
    y=np.arange(len(show));plt.figure(figsize=(8,7))
    plt.errorbar(show.logFC,y,xerr=np.array([show.logFC-show.bootstrap_ci_low,show.bootstrap_ci_high-show.logFC]),fmt='o',color='#ce5146',capsize=2)
    plt.yticks(y,show.index);plt.axvline(1,c='gray',ls='--');plt.xlabel('Mean paired log2FC; patient bootstrap 95% interval')
    plt.title('Top 20 by effect among primary upregulated candidates');savefig('04_candidate_effects')
    genes=['S100P','SFN','MDK','LAMC2','THBS2','CYP3A5']
    fig,axs=plt.subplots(2,3,figsize=(12,7))
    for ax,gene in zip(axs.flat,genes):
        for i,patient in enumerate(ids):
            vals=[normal.at[gene,patient],tumor.at[gene,patient]]
            ax.plot([0,1],vals,c='gray',alpha=.22,lw=.7)
        ax.boxplot([normal.loc[gene,ids].dropna(),tumor.loc[gene,ids].dropna()],positions=[0,1],widths=.25,showfliers=False)
        ax.set_xticks([0,1],['Adjacent','PDAC']);ax.set_title(gene);ax.set_ylabel('Log2 abundance')
    fig.tight_layout();savefig('05_paired_candidates')
    (OUT/'analysis_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

    tablecols=['logFC','adj.P.Val','complete_pairs','fraction_pairs_tumor_higher','bootstrap_ci_low','bootstrap_ci_high']
    lines=['|蛋白|平均 log2FC|BH FDR|完整配对数|患者内升高比例|Bootstrap 95%区间|','|---|---:|---:|---:|---:|---|']
    for gene,row in candidates.head(15).iterrows():
        lines.append(f'|{gene}|{row.logFC:.3f}|{row["adj.P.Val"]:.2e}|{int(row.complete_pairs)}|{row.fraction_pairs_tumor_higher:.1%}|[{row.bootstrap_ci_low:.3f}, {row.bootstrap_ci_high:.3f}]|')
    report=f'''# 胰腺癌组织蛋白组：第一阶段分析报告

**状态：已完成组织配对分析；类器官数据仍在下载，尚未参与统计；正常胰管样本身份尚未完成核实。**

## 研究问题与结论边界

寻找胰腺导管腺癌相对配对癌旁组织稳定升高的蛋白，形成待验证候选清单。结果支持的是组织水平的差异丰度关联，不能直接证明蛋白为治疗靶标、癌细胞依赖、药物敏感性或肿瘤特异性。癌旁不是健康正常胰腺；本报告不是四组整合分析的完成版。

## 数据与设计

数据为 Cao 等 Cell 2021 胰腺癌研究经 LinkedOmics 公开的 LC-MS/MS 基因层面蛋白丰度矩阵。原矩阵 140 个肿瘤、75 个非肿瘤列、11,662 个蛋白。依据临床病理类型排除 5 例腺鳞癌，取 64 位同时有 PDAC 与癌旁数据的患者，形成 128 个样本。75 个非肿瘤列中 67 个可与临床病例匹配，另 8 个尚未核实组织来源，未用于主分析。论文的 9 个正常胰管组织不能简单等同于这 8 列。非配对的 PDAC 也未混入主模型。

输入为已处理的 log2 丰度，不重复取对数或对所有数据重新归一化。原研究使用 TMT、MSFragger/Philosopher/TMT-Integrator 管线；该丰度输出的尺度解释另见所存来源。采用基因层面蛋白汇总，不能分辨同一基因的全部蛋白异构体。

## 可复现方法

每个蛋白先按患者计算肿瘤减癌旁，仅使用完整配对；不少于 45/64 对（70%）且差值方差大于 0 才检验。无缺失值填零、无差异检验插补。limma 截距模型对配对差值进行 robust empirical Bayes，trend=FALSE；对全部 {len(tab):,} 个被检验蛋白共同作 BH 校正。主阈值 FDR<0.05 且平均 log2FC≥1（至少 2 倍）。下调采用对称阈值≤−1。95%模型区间在完整结果表中，另作 1,000 次患者对 bootstrap，种子 20261221。

PCA 只为探索性可视化：保留至少80%样本被检测的蛋白，缺失值以每蛋白中位数填充，不用于任何差异检验。该 PCA 未逐蛋白单位方差缩放，较高方差蛋白对坐标影响更大；连线表示患者配对。

## 实际结果

{len(tab):,} 个蛋白通过筛选；143 个达到升高阈值，273 个达到降低阈值。下表为升高候选中按平均效应排序的前15个，不代表治疗价值的排序。

{chr(10).join(lines)}

## 稳健性验证

- 将覆盖率提高至80%（至少52对）后，共检验{len(strict):,}个蛋白，发现{int(strict.up_candidate.sum())}个升高、{int(strict.down_candidate.sum())}个降低。原143个升高候选中，{summary['primary_up_surviving_coverage80']}个仍通过同一效应与FDR阈值。未通过覆盖率的蛋白不能等同于反向或无效。
- 原143个升高候选中，{summary['primary_up_wilcoxon_FDR_lt05']}个在全体被检验蛋白的配对Wilcoxon分析中仍FDR<0.05；{summary['primary_up_bootstrap_lower_gt0']}个的bootstrap均值差95%区间下限>0，{summary['primary_up_bootstrap_lower_ge1']}个下限≥1。
- 肿瘤细胞含量采用同一病例多个病理估计的算术平均；≥50%的子集仅{audit['high_cellularity_pairs']}对。143个候选中有{summary['primary_up_high_cellularity_tested']}个在子集中达到覆盖率要求，其中{summary['primary_up_high_cellularity_positive']}个效应仍为正，{summary['primary_up_high_cellularity_up']}个仍满足上调阈值。样本较少，该检查仅作敏感性支持，不能完全排除基质、免疫细胞或病例构成混杂。
- 独立使用SciPy配对t检验与R中的普通t检验核对，p值一致；limma平均效应与直接患者均值的最大误差为{summary['max_mean_effect_error']:.2e}。未收缩t检验、Wilcoxon和limma不是同一模型，不要求p值相同。
- 0.585、1和1.5三种效应阈值的完整结果见 threshold_sensitivity.csv。bootstrap方向比例/超阈值比例不是蛋白真实致病概率，也不是每次重做FDR后的入选频率。

## 靶标解释与下一步

S100P、SFN、MDK、LAMC2、THBS2等值得进入证据核查；THBS2、LAMC2、MDK等也被原研究报告，属于对原队列已知发现的再分析支持，不能称为独立外部验证或新发现。细胞外基质、免疫或分泌相关信号可能反映细胞组成。优先级还需结合正常组织表达、细胞来源、可药性、独立队列或依赖性实验。

类器官原文聚焦的 CYP3A5 在本组织配对分析中 log2FC={tab.loc['CYP3A5','logFC']:.3f}、FDR={tab.loc['CYP3A5','adj.P.Val']:.2e}，虽然显著升高，却未达到预设2倍阈值，因此不进入143个主升高候选。MET、MUC1等也不应因已有文献而事后放宽主筛选阈值；可保留为预先关注的补充证据对象。

类器官 PXD031663 公开目录包含原始RAW、pepXML搜库结果和样本表，没有可直接比较的最终蛋白定量矩阵。下载后仍须完成/获得TMT报告离子定量、校正与批次设计核查。两条PDO系、两批实验、多个药物处理时间点不能当作36名患者；分级文件不是独立生物学重复。优先评估7天CBZ相对7天DMSO的匹配对照。不同研究的组织与类器官不直接拼接。

## 局限与课程要求

癌旁受肿瘤微环境影响；正常胰腺/正常胰管身份缺口尚未补齐；缺失不随机可能使在癌旁难检测的强上调蛋白被过滤；TMT比值压缩可能低估差异；患者配对不能去除所有技术和生物混杂。均值倍数是几何平均比的解释，不是算术平均原始强度比。缺少独立外部验证和功能实验，因此最终用词应是“候选靶标筛选”，不宜宣称“确定治疗靶标”。探索性通路结果见另附Reactome报告。本阶段尚未完成独立正常组织确认、类器官定量、最终课程论文/PPT。

AI使用披露：本阶段由Codex辅助组织公开数据、生成分析脚本、执行统计与撰写说明；代码和原始输出保留。学生需理解每一步、核查样本来源、检查统计假设并披露采用/修改部分，不应将自动生成文字或差异分析当成实验验证。

## 来源

1. Cao et al. Proteogenomic Characterization of Pancreatic Ductal Adenocarcinoma. Cell (2021). DOI: 10.1016/j.cell.2021.08.023. https://pmc.ncbi.nlm.nih.gov/articles/PMC8654574/
2. 数据入口：https://linkedomics.org/data_download/CPTAC-PDAC/ ，输入SHA256见 results/input_audit.json。
3. TMT-Integrator输出说明：https://fragpipe.nesvilab.org/docs/tutorial_fragpipe_outputs.html
4. Ritchie et al. limma powers differential expression analyses for RNA-sequencing and microarray studies. Nucleic Acids Research (2015). DOI:10.1093/nar/gkv007。
5. 类器官原文：https://pmc.ncbi.nlm.nih.gov/articles/PMC11269815/ ，DOI:10.1016/j.isci.2024.110289；数据：https://www.ebi.ac.uk/pride/archive/projects/PXD031663

## 图件

![样本质量检查](figures/01_sample_qc.png)

![配对样本PCA](figures/02_pca.png)

![差异蛋白火山图](figures/03_volcano.png)

![候选效应及bootstrap区间](figures/04_candidate_effects.png)

![重点蛋白患者内变化](figures/05_paired_candidates.png)
'''
    (ROOT/'组织蛋白组_阶段报告.md').write_text(report,encoding='utf-8')
    # Standalone view with embedded figures and the same report text for easy review.
    images=''.join(f'<h2>{html.escape(p.stem)}</h2><img src="data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}"/>' for p in sorted(FIG.glob('*.png')))
    body=f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>组织蛋白组阶段报告</title><style>body{{font:16px/1.7 system-ui;max-width:1100px;margin:40px auto;padding:0 24px;color:#182330}}pre{{white-space:pre-wrap;font:inherit}}img{{max-width:100%;height:auto}}h1{{color:#154a6f}}</style><h1>胰腺癌组织蛋白组：阶段分析</h1><pre>{html.escape(report)}</pre>{images}</html>'
    (ROOT/'组织蛋白组_阶段报告.html').write_text(body,encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
