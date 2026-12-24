# 胰腺癌质谱蛋白质组课程项目

当前是组织数据的可复现阶段结果，不是完成四类样本的最终报告。类器官后台下载单独进行，脚本不会将原始RAW误认为定量表。

## 查看结果

- `组织蛋白组_阶段报告.md`：方法、真实结果、验证和局限。
- `组织蛋白组_阶段报告.html`：无需联网即可查看报告及图片。
- `results/all_tested_proteins_with_robustness.csv`：7,997个被检验蛋白的完整统计；用Excel打开。
- `results/up_candidates_143.csv`：143个升高候选，不是143个已验证治疗靶标。
- `results/down_candidates_273.csv`：273个降低候选。
- `results/paired_patient_manifest.csv`：64位患者的配对及临床信息。
- `Reactome_探索性通路分析.md`、`results/reactome_ora_up.csv`、`results/reactome_ora_down.csv`：探索性通路过度代表分析。
- `figures/`：PNG查看图，PDF矢量图用于论文和PPT。

## 数据来源与取得

https://linkedomics.org/data_download/CPTAC-PDAC/

本项目使用同级目录 `../LCMS_蛋白组数据/01_02_非肿瘤对照与胰腺癌组织_CPTAC/` 的两个 `proteomics_gene_level_MD_abundance_*.tsv` 和 `clinical_table_140.tsv`。原始下载CCT和临床表保留在该目录；SHA256见 `results/input_audit.json`。文件移动后需要保持这一相对关系，或者修改 prepare_tissue.py 中 DATA 路径。

源数据列名normal不能直接解释为健康胰腺。8个未匹配临床ID的对照列已隔离并注明未分类，未用于主统计；不替换为9个正常胰管的论文样本数。

## 方法和字段

主分析先按患者作差（PDAC减癌旁）。每蛋白不少于45个完整配对；使用limma robust empirical Bayes截距模型，BH FDR<0.05和平均log2FC≥1筛升高候选，≤−1筛降低候选。`logFC`是平均配对log2差值，`adj.P.Val`是主分析BH FDR，`CI.L/CI.R`为模型区间，`bootstrap_ci_low/high`为患者对bootstrap百分位区间。没有推断性缺失插补。`AveExpr`来自差值矩阵，不是两组原始平均丰度，不宜当作表达水平作解释。

`coverage80_*`表示提高完整配对阈值后重算；`high_cellularity_*`表示仅11个高细胞含量患者的探索性检查；`wilcoxon_BH`是在全部主分析蛋白中校正的配对Wilcoxon检验。`stability_supported_up`综合覆盖率、bootstrap方向和Wilcoxon证据，是本项目操作性标签，不是靶标真实性概率。空值代表未达到该分析的检验要求。

所有效应与比例都依赖本队列；差异表达、富集或类器官可检测性不能证明因果、可药性、安全性。原队列文献结果只能作内部一致性检查，不作独立验证。

## 重现

当前使用Python3.12.10、NumPy2.2.3、pandas2.2.3、SciPy1.16.3、scikit-learn1.8.0、matplotlib3.10.8；R4.4.2、limma3.62.2、statmod1.5.1。完整R环境见 `results/R_sessionInfo.txt`。

首次需准备上述Python依赖，并在当前项目根目录运行：

```powershell
$env:LC_ALL='Chinese (Simplified)_China.utf8'
& 'C:\Program Files\R\R-4.4.2\bin\Rscript.exe' pancreatic_proteomics/scripts/install_r_dependencies.R
python pancreatic_proteomics/scripts/fetch_annotations.py
```

已有输入和注释后，运行 `pancreatic_proteomics/run_analysis.ps1`，无需重新联网。若R安装位置不同，请修改脚本中的Rscript路径。随机种子20261221；bootstrap1000次；时间/平台可能导致浮点末位差异。

Reactome为官方current目录的日期快照，具体下载日期及文件hash见 provenance/annotation_download_manifest.json；请保留同一快照，不能用日后更新的GMT期待结果逐位一致。上/下调方向分别进行BH，背景为实际通过主检验且有Reactome注释的蛋白。

## 课程写作与AI披露

`analysis_plan.md`保留运行前确定的主要比较及敏感性方案；通路分析随后加入，明确标为探索性。脚本、原始结果和文档均由Codex辅助生成，独立实现核对了均值、普通t检验和样本配对。学生仍需理解方法、检查生物学解释、按课程要求披露采用和修改内容。最终论文应待类器官定量和正常组织身份核实后更新，不能把本阶段文档直接声称为四组分析的终稿。
