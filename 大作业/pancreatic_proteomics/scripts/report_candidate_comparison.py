from pathlib import Path
import json
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parents[1];out=root/'results/organoid/candidate_comparison'
s=json.loads((out/'comparison_summary.json').read_text())
d=pd.read_csv(out/'candidate_two_batch_summary_EXPLORATORY.csv')
offsets=pd.read_csv(out/'background_normalization_offsets.csv')
supported=d[d.descriptively_supported].copy()
strong=supported[supported.absolute_mean_log2FC>=np.log2(1.5)].copy()
strong[strong.opposite_to_tissue].to_csv(out/'opposite_candidates_at_least_1p5fold_EXPLORATORY.csv',index=False,encoding='utf-8-sig')
lines=['# 胰腺癌类器官候选蛋白：CBZ处理与对照的探索性比较','',
'## 目的与结论边界','',
'目的：用现有未损坏分级，比较PDM24和PDM30中7天CBZ（clobetasol propionate，丙酸氯倍他索；样本表CBZ_20）处理相对同时间DMSO对照的候选蛋白相对丰度，并与组织差异方向对照。',
'本报告是已经实际执行的探索性通道比值分析，不是完整原论文复现，也不是经过蛋白层FDR验证的差异蛋白清单。药后方向相反不等于恢复正常表达，更不证明蛋白介导药效。','',
'## 数据','',
'组织候选416个（143升高、273降低）；类器官项目PXD031663，使用42个可读取分级，第一批22个、第二批20个。分级是分离后的技术组分，不是独立生物学重复。其他缺失或损坏分级不纳入，也未恢复下载。',
'原文：[iScience研究全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11269815/)。类器官没有正常类器官质谱对照，因此不判断相对正常组织的类器官基线升降。','',
'## 处理流程与原理','',
'1. RAW转换成mzML，逐扫描解码质心峰并验证数组长度、数值及扫描计数。缓存120–136 m/z内全部峰。',
'2. 用现有搜索结果按扫描竞争，WeightedEvalue高分优先；目标/诱饵同分采用诱饵，不同肽序列/电荷同分排除。要求肽长≥7及未校准绝对质量误差≤3 ppm；排除133个目标/诱饵混合肽序列。分批次和电荷按完整同分块计算(D+1)/T及单调q，采用探索性PSM q≤0.01。原始搜索库的平衡未独立核实，不能将此称为蛋白FDR≤1%。',
'3. 恢复搜索XML所有alternative_protein。严格层仅保留所有观察到的蛋白accession均可映射到同一个基因的肽段；同一accession异构体合并到母accession作基因层解释。出现未解析accession的匹配保存在扩展表中，不用于主要摘要。此规则不是完整FASTA层面的唯一肽验证。',
'4. 比较通道：PDM24对照129C、CBZ 130N；PDM30对照134N、CBZ 134C。采用理论m/z 129.137790、130.134825、134.148245、134.154565；主分析±5 ppm，±10 ppm作敏感性检查。这些提取设置是本次探索分析的选择，未声称为原作者定量参数。',
'5. 每个通道窗口必须恰有一个正强度峰才能计算该对照/处理比值；无峰、多峰或零值均记缺失，不补零、不加伪计数。计算log2(CBZ强度/DMSO强度)。',
'6. 先对同一肽序列的多张谱图取log2比值中位数，减少重复碎裂次数的权重。对每批次/类器官，用全部合格且有成对定量的肽序列中位数作中心校正，再对每个基因的肽段比值取中位数。背景不是仅由候选构成。该校正假定大多数肽段总体没有系统变化，故同时提供未经中心校正的结果。',
'7. 两批均有至少2个严格层肽序列、药效方向一致、原始与中心校正方向一致、5与10 ppm方向一致的项目，标为“描述性方向支持”。不计算差异显著性p值；两个批次的独立生物学重复性质未确证。',
'8. 两批中心校正log2比值均值的反对数作为几何平均倍数。与组织log2FC符号相反仅称“方向相反候选”。接近1的倍数即使方向一致，也不应称为具有生物学意义的明显变化。','',
'## 实际结果','',
f'- 有严格层定量肽段的组织候选：{s["strict_candidates"]}/416。',
f'- 至少在一条类器官中可作两个批次比较的候选：{s["two_batch_candidates"]}/416。',
f'- 两批比较共{s["two_batch_gene_model_rows"]}条“候选×类器官”记录；符合上述描述性方向支持标准的有{s["descriptively_supported_rows"]}条，其中{s["descriptively_supported_opposite_rows"]}条与组织方向相反。',
f'- 描述性方向支持记录涉及{supported.gene.nunique()}个不同候选；方向相反记录涉及{supported.loc[supported.opposite_to_tissue,"gene"].nunique()}个不同候选。不同模型的记录不能重复相加称为不同蛋白数。',
'- 另以几何平均倍数≥1.5或≤1/1.5作为描述性幅度筛选（非统计显著性阈值）：PDM24有34个、PDM30有19个方向支持候选；其中与组织方向相反分别10个、7个。两模型可能包含同一个基因。完整名单见opposite_candidates_at_least_1p5fold_EXPLORATORY.csv。',
'- 未进入严格比较表的候选表示证据不足或映射不明确，不等于蛋白不存在或药物无效。','']
for model in ['PDM24','PDM30']:
    sub=d[(d.model==model)&d.descriptively_supported].sort_values('absolute_mean_log2FC',ascending=False)
    lines += [f'### {model}：描述性方向支持的候选（按变化幅度，最多列20项）','',
      '|候选蛋白|类器官|在癌组织中的方向|加CBZ后的方向|CBZ/DMSO相对丰度倍数|两批支持的肽序列数|',
      '|---|---|---|---|---:|---|']
    for r in sub.head(20).itertuples():
        tissue_direction='升高' if r.tissue_log2FC>0 else '降低'
        drug_direction='升高' if r.mean_centered_log2FC>0 else '降低'
        lines.append(f'|{r.gene}|{r.model}|{tissue_direction}|{drug_direction}|{r.geometric_mean_fold_change:.3f}|{int(r.batch1_peptides)}/{int(r.batch2_peptides)}|')
    if not len(sub):lines.append('|无符合全部描述性筛选条件的项目|—|—|—|—|—|')
    lines.append('')
    lines += ['注：“在癌组织中的方向”为癌组织相对癌旁组织的方向；“加CBZ后的方向”为同一类器官中CBZ相对DMSO的方向。两批肽序列数依次为批次1/批次2。','']
lines += ['### 批次一致性图','',
'![两个批次候选变化的一致性](results/organoid/candidate_comparison/candidate_batch_agreement.png)','',
'蓝色为满足描述性支持标准的记录，灰色为其他可比较记录。坐标为中心校正log2(CBZ/DMSO)。','',
'## 生长与增殖：独立的文献证据','',
'原文将PDM30描述为CBZ较敏感的模型、PDM24为较低响应模型；以类器官最大投影面积（MIP）衡量形态/生长响应，并报告PDM30接受7天CBZ后Ki67增殖指标随剂量下降。这支持药物可影响特定模型的生长与增殖，但这些是原文结果，本次没有重算逐孔成像数据。',
'本次质谱的CBZ_20与原文单剂量筛查30 µM不完全相同；不能给本次20 µM蛋白变化附上其他剂量的精确生长抑制率。MIP面积减小不能直接等同细胞死亡，蛋白比值变化也不能证明该蛋白是药物靶点。','',
'## 限制与后续验证','',
'- 部分分级缺失会影响候选覆盖及肽段构成，尤其两个批次保留分级不完全相同。',
'- 未取得批次试剂同位素杂质校正矩阵，未实施同位素串扰校正；未按前体纯度、报告离子信噪比过滤，低信号和共分离干扰可影响比值并造成比值压缩。因此全部结果必须保留探索性标签。',
'- 使用观察映射与当前reviewed accession注释，不能完全覆盖2020搜索库中的未审阅条目与序列变体。',
'- 无蛋白层FDR验证，无可靠的跨患者重复统计，不把方向性筛选称为显著差异或因果靶标。',
'- 可优先对变化幅度较大、两批一致、多个肽段支持的候选做免疫印迹或靶向质谱验证，再用基因干预/救援实验判断功能。','',
'## 文件与复现','',
'- 完整两批候选结果：[candidate_two_batch_summary_EXPLORATORY.csv](results/organoid/candidate_comparison/candidate_two_batch_summary_EXPLORATORY.csv)',
'- 分批次及映射分层结果：[candidate_effects_by_batch_EXPLORATORY.csv](results/organoid/candidate_comparison/candidate_effects_by_batch_EXPLORATORY.csv)',
'- 全部416候选可评估性：[all_416_candidate_availability.csv](results/organoid/candidate_comparison/all_416_candidate_availability.csv)',
'- 归一化偏移：[background_normalization_offsets.csv](results/organoid/candidate_comparison/background_normalization_offsets.csv)',
'- 方向相反且达到1.5倍幅度：[opposite_candidates_at_least_1p5fold_EXPLORATORY.csv](results/organoid/candidate_comparison/opposite_candidates_at_least_1p5fold_EXPLORATORY.csv)',
'- 实际计算入口：scripts/compare_candidate_reporters.py；报告生成：scripts/report_candidate_comparison.py。运行只读取本地缓存，不下载。','']
(root/'类器官候选蛋白_药物对照比较_探索性报告.md').write_text('\n'.join(lines),encoding='utf-8')
print('Report saved',flush=True)
