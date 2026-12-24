# Reactome通路富集：探索性补充分析

以主分析通过检验且有Reactome人类通路注释的5,622个蛋白为背景。上调/下调候选分别有100/188个可映射到背景。
分别进行单侧超几何过度代表检验，每个方向统一对全部1,349条符合条件的人类通路做BH校正；背景内成员数限制为10–500。没有使用全基因组作为背景。

该补充分析在首轮差异结果后加入，属于探索性解释。通路重叠会产生相关条目；不能由富集直接推断通路被激活、抑制或证明治疗靶点。

## 升高候选

FDR<0.05的通路数：38。

|通路|命中数|背景内通路成员|富集倍数|BH FDR|
|---|---:|---:|---:|---:|
|Extracellular matrix organization|27|218|6.96|3.43e-13|
|Collagen formation|14|57|13.81|3.46e-10|
|Assembly of collagen fibrils and other multimeric structures|12|42|16.06|1.64e-09|
|Degradation of the extracellular matrix|13|89|8.21|1.26e-06|
|Non-integrin membrane-ECM interactions|11|63|9.82|2.49e-06|
|Collagen biosynthesis and modifying enzymes|9|38|13.32|2.96e-06|
|Collagen degradation|9|42|12.05|6.48e-06|
|Developmental Lineage of Pancreatic Ductal Cells|7|21|18.74|6.48e-06|
|Developmental Lineage of Pancreatic Endocrine Mid Progenitor Cells|7|21|18.74|6.48e-06|
|Developmental Cell Lineages|7|22|17.89|7.03e-06|

## 降低候选

FDR<0.05的通路数：41。

|通路|命中数|背景内通路成员|富集倍数|BH FDR|
|---|---:|---:|---:|---:|
|Metabolism of amino acids and derivatives|39|254|4.59|2.69e-13|
|Cotranslational targeting of proteins to the endoplasmic reticulum|26|132|5.89|4.30e-11|
|Protein localization|35|246|4.25|4.30e-11|
|Branched-chain amino acid catabolism|9|21|12.82|3.03e-06|
|Digestion|7|11|19.03|3.33e-06|
|Digestion and absorption|7|13|16.10|1.36e-05|
|Selenoamino acid metabolism|16|101|4.74|3.29e-05|
|Response of EIF2AK4 (GCN2) to amino acid deficiency|13|91|4.27|1.42e-03|
|Synthesis, secretion, and deacylation of Ghrelin|5|11|13.59|2.06e-03|
|Peptide chain elongation|12|84|4.27|2.06e-03|

来源：Reactome官方人类通路GMT快照，下载时间、URL及SHA256保存在 provenance/annotation_download_manifest.json。
https://reactome.org/download/current/ReactomePathways.gmt.zip

![Reactome通路富集](figures/06_reactome_ora.png)