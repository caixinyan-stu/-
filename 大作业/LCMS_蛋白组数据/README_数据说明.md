# 胰腺 LC–MS/MS 蛋白组数据下载说明

本目录先整理处理后的蛋白定量表和样本信息。用户随后要求下载 PXD031663 全部类器官数据，已启动该项目的完整下载。实时进度见 `03_胰腺癌类器官_PXD031663/full_download_status.json`。当 `verified_files` 等于 `total_files`（193），且生成 `full_project_sha256.tsv` 时，表示完整项目下载和本地校验已完成。

## 已下载的组织蛋白定量数据

目录：`01_02_非肿瘤对照与胰腺癌组织_CPTAC`

来源论文：Proteogenomic Characterization of Pancreatic Ductal Adenocarcinoma，Cell，2021。

- 论文：https://pmc.ncbi.nlm.nih.gov/articles/PMC8654574/
- 作者指定的处理数据入口：https://linkedomics.org/data_download/CPTAC-PDAC/
- 原始质谱数据平台：https://pdc.cancer.gov/pdc/

| 文件 | 内容 | 验证后的矩阵规模 |
| --- | --- | --- |
| proteomics_gene_level_MD_abundance_tumor.cct | 胰腺癌组织全蛋白组，基因层级汇总，来源标注 median-normalized intensity | 11,662 行 × 140 个样本 |
| proteomics_gene_level_MD_abundance_normal.cct | 非肿瘤对照全蛋白组，基因层级汇总，来源标注 median-normalized intensity | 11,662 行 × 75 个样本 |
| 同名 .tsv 文件 | 上述 .cct 的制表符分隔副本，保留全部表格值 | 与 .cct 相同 |
| clinical_table_140.tsv | 140 位肿瘤病例的公开临床注释 | 140 行 × 39 个字段 |
| sample_groups.tsv | 两个蛋白矩阵的样本分组和临床注释匹配情况 | 215 条样本记录 |
| download_manifest.json | 下载来源、文件大小、SHA-256 与矩阵维度 | 3 个源文件 |

矩阵首行是样本编号，首列是基因符号。原始 .cct 是制表符分隔文本，可用 R、Python 或 Excel 文本导入功能读取。没有自行增加对数变换、缺失值填补或批次校正。这里的“基因层级”是质谱蛋白定量结果按基因汇总，属于蛋白组数据。

### 非肿瘤对照的解释

原论文包含癌旁组织和正常胰管组织。下载页的 normal 矩阵共 75 列，其中 67 个样本编号能匹配到提供的 140 位病例临床表，其余 8 个编号不在该临床表中。不能仅凭这个临床表确定这 8 个样本的具体组织来源。`sample_groups.tsv` 标出匹配结果，但不为未确认的样本编造组织亚型。

因此，这份 normal 矩阵应标注为“非肿瘤对照”，不能将全部 75 个样本描述成健康供体的完整正常胰腺。原论文的总体入组数量与最终下载矩阵列数有差别，以具体文件样本编号为准。

## 已下载的类器官样本信息

目录：`03_胰腺癌类器官_PXD031663`

来源论文：Pancreatic cancer organoid-screening captures personalized sensitivity and chemoresistance suppression upon cytochrome P450 3A5-targeted inhibition，iScience，2024。

- 论文：https://pmc.ncbi.nlm.nih.gov/articles/PMC11269815/
- 项目：https://www.ebi.ac.uk/pride/archive/projects/PXD031663
- 文件目录：https://ftp.pride.ebi.ac.uk/pride/data/archive/2024/05/PXD031663/

| 文件 | 内容 |
| --- | --- |
| PRIDE_sample_information.xlsx | 原始样本说明，包括 PDM-24/PDM-30、处理、时间、TMT 通道和批次信息 |
| PRIDE_project.json | PRIDE 项目元数据，包括质谱方法 |
| PRIDE_files.json | 完整的 193 条公开文件元数据 |
| PRIDE_file_manifest.csv | 文件名、字节大小、类型和 HTTPS 下载地址 |

该项目采用 TMT 标记和 Q Exactive HF LC–MS/MS。已核对完整公开文件目录，其内容为 96 个 .raw 文件、96 个 .pepXML 搜库结果以及 1 个样本说明文件。目录未提供独立的蛋白定量矩阵。本次已下载样本说明，尚未获得类器官蛋白定量表；样本说明和文件清单不可当作蛋白丰度数据使用。

仅原始 .raw 文件总计 28,478,706,511 字节，整个项目总计 40,326,268,208 字节。完整下载正在写入同一类器官目录，下载中的文件使用 `.part` 后缀，完整传输并校验字节数后恢复原文件名。所有文件完成后生成 `full_project_sha256.tsv`，记录本地 SHA-256。PRIDE 元数据未提供这些文件的上游校验码，因此验证范围是清单字节数与本地文件哈希记录。

## 下载与验证范围

- 组织矩阵已检查表格维度、每行列数、样本编号和数值字段，并在清单中保存 SHA-256。
- 类器官样本信息已确认可以作为 XLSX/ZIP 打开，已检查内部样本与 TMT 通道字段。
- 这次交付含组织全蛋白组及必要样本信息，不包含其他组学数据。
- PMC 附件下载曾返回网页验证页，未将这些返回内容保存成 Excel/PDF 数据。失败诊断记录置于 `_diagnostics`。
