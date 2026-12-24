# 类器官处理续接记录

## 最新：候选通道直接比较已完成（用户要求优先给变化表）

本轮已实际运行scripts/compare_candidate_reporters.py。首轮99977因NPZ每次索引重复解压效率低主动停止PID44108，修正每文件一次读入数组后会话71768完成退出0。42分级均匹配到缓存扫描，未匹配扫描0。输出results/organoid/candidate_comparison；报告为类器官候选蛋白_药物对照比较_探索性报告.md，report_candidate_comparison.py已运行完成。

本次缩小为候选探索性相对丰度，不冒称蛋白层FDR完整流程完成。PDM24比较129C对照/130N处理，PDM30比较134N对照/134C处理；理论报告质量分别129.137790、130.134825、134.148245、134.154565，5ppm主分析10ppm敏感性；窗口必须唯一正强度峰，不填补缺失。全部合格肽段背景作批次/模型中位数中心校正；每肽中位数再每基因中位数，保留原始比值。映射严格层为所有已观察accession能映射到一个基因，isoform归母accession；有未知或多基因的归属不进入主要摘要。无蛋白FDR/完整FASTA唯一性/试剂同位素校正/前体纯度及SNR过滤，不做p值。

416候选中146有严格层定量肽，126在至少一模型可比较两批；251条基因×模型记录。两批各≥2肽、方向一致且原始/中心校正和5/10ppm方向一致的124条记录（80个不同候选）：PDM24升31降34，PDM30升27降32。与组织方向相反44条（36基因），PDM24为25、PDM30为19。进一步几何平均变化幅度≥1.5倍，方向相反PDM24为10、PDM30为7。这里均为描述性筛选，不是显著差异蛋白。

示例中心校正CBZ/DMSO几何平均倍数：PDM24 CRABP2 0.231、ALDH1A1 3.729、TRIM29 0.476、PIGR 0.490；PDM30 PLOD2 0.395、PIGR 0.639、P4HA1 0.665。上述与组织方向相反。PDM24 S100P3.771、WFDC2 4.929为组织升高后药物仍升高，不能全称逆转。文献PDM30较敏感及Ki67降低与本次比值分开，20µM质谱与30µM筛查不等剂量，不推死亡率或蛋白因果。

检查通过：42分级扫描全部匹配，倍数有限，峰质量误差及强度分位数已核查，两批一致性PNG已视觉检查。报告与CSV可交付探索性结果；完整蛋白层验证仍未完成。下载没有恢复。汇报已改为2026-12-24 12:00一次性任务cfd16468-e37e-4d63-ad88-0d8517b6a288，后续汇报应读取本段，不再声称第六步未启动。

## 2026-12-22 本轮完成结果（覆盖下方运行状态）

refine_partial_psm_q.py会话76439完成退出0。133个混合序列涉及404条原符合条件PSM，排除后剩542,444条符合条件的竞争胜出匹配；485,633条目标PSM达到探索性q≤0.01，对应118,070个肽序列。已生成refined_psm_and_group_diagnostics.json。53,080个已观察证据组中39,966目标组、13,114诱饵组，6,664组有至少两条组内独有序列；这是未做蛋白层FDR的诊断分组，绝非检出53,080个蛋白。组表observed_protein_evidence_groups_NOT_FDR_VALIDATED.csv.gz，映射peptide_evidence_group_membership.csv.gz。

当前本轮计算进程已结束。第4阶段的既定歧义排除重算已完成（探索性q及原库假设限制仍保留）；第5阶段证据分组已完成但蛋白层质量控制未完成。进度可记4/8阶段完成，下一步蛋白证据组可靠性评估及TMT定量。不得把阶段完成理解为已确认蛋白FDR。下载仍停止。

## 2026-12-22 23:18 本轮实际推进：歧义排除后重算

新脚本scripts/refine_partial_psm_q.py已运行，会话76439；先检查会话和refined_psm_and_group_diagnostics.json，勿重复启动。它直接读取已完成的逐扫描竞争表与全部蛋白映射，排除目标/诱饵混合序列，按原方案分批次/电荷、同分块计算探索性PSM q。还将所有符合条件的目标和诱饵蛋白按完全相同的已观察肽序列集合归为证据组，输出组成员及组间共享肽信息。这不是完整FASTA唯一性，不是已验证蛋白FDR，不能直接当最终蛋白数量。

23:18时scan_competition_refined_PSM_q_NOT_PROTEIN_VALIDATED.csv.gz已经写出约49.95MB，refined_psm_q01_targets_NOT_PROTEIN_VALIDATED.csv.gz正在写出；必须等会话退出并读取diagnostics后再用统计数。脚本内已检查q单调、无重复批次/分级/scan和通过匹配不含混合序列。

本轮查找项目目录未找到FASTA或独立TMT参数文件；不是已证明电脑全盘没有。读取样本表再次确认批次与通道对应。后续需谨慎处理无完整搜索库导致的蛋白层错误率及归属限制，不恢复下载。

进度条仍按固定8阶段：1–3完成，4修订运行，5映射完成/证据组处理中，6–8未完成。新每30分钟自动任务cfd16468-e37e-4d63-ad88-0d8517b6a288有效，旧任务已删除。用户明确要求每次报告实际新增与运行状态；每轮也必须继续本地处理，不仅轮询。

## 本轮结束状态（2026-12-22，映射恢复也已完成）

会话95717已收取，退出0。42份XML全部恢复完毕，声明的蛋白数量核查均无不一致。146,734个符合筛选条件的肽序列均找到映射，其中110,523个可映射多个蛋白，133个序列同时关联目标与诱饵。文件eligible_peptide_all_protein_mappings.csv.gz及protein_mapping_complete.json已生成；当前没有仍运行的转换、窗口提取、PSM竞争或映射恢复进程，不重启这些完成步骤。

下一步首先将这133个混合目标/诱饵序列纳入歧义排除并重算探索性PSM q；此前485,929是该排除之前的中间数，不作为最终检出。随后使用完整共享肽映射进行可追溯蛋白分组与蛋白层错误率评估，并利用reporter_windows缓存定量。仅有当前reviewed UniProt映射，2020搜索库含tr、cu和isoform，不能把首个蛋白或唯一已知基因等同唯一归属。原始数据库路径在XML为/hpcf/authorized_apps/proteomics_apps/database/20200422/HUMAN/human_ft_mc2_c57_TMTpro.fasta.mdx；完整FASTA及目标诱饵平衡尚需本地核实。停止下载仍有效，遇到无法从本地解决的资料缺口需如实限制结论，不恢复网络下载。

## 最新续接补充（2026-12-22，窗口缓存和PSM诊断完成）

本段覆盖下方运行状态：extract_local_reporter_windows.py会话61673已完成，退出0，42/42成功。1,462,549张MS2中缓存36,736,052个120–136 m/z质心峰；18,997张扫描窗口无峰，缓存232,558,983字节。已验证数组解码、扫描唯一性与数量、缓存回读。窗口无峰不是蛋白不存在，不能填成零表达。

partial_psm_competition.py首次运行因pandas的.T转置与T列同名而失败，已修为显式列索引，重跑会话7410完成退出0。算法：每个扫描跨电荷取最大WeightedEvalue；目标/诱饵同分由诱饵获胜；不同肽序列或不同电荷同分排除；肽长≥7且未作校准/同位素修正的绝对质量误差≤3ppm；按批次与电荷分层，在完整同分块上累积(D+1)/T并计算单调q值。共1,222,106次扫描竞争、542,848个符合筛选条件的胜出匹配；485,929个目标PSM达到探索性q≤0.01，涉及118,168个不同肽序列。结果psm_competition_diagnostics.json及scan_competition_PSM_q_NOT_PROTEIN_VALIDATED.csv.gz、psm_q01_targets_NOT_PROTEIN_VALIDATED.csv.gz。

这些数字不是最终蛋白鉴定，不可称蛋白FDR≤1%；原始目标/诱饵数据库平衡假设待核实，未复刻原版JUMP校准或蛋白过滤。质量误差筛选为保守限制，可能损失带同位素误差的真实匹配。旧189条初筛组织候选仍不等于最终覆盖，更无表达逆转结果。

发现原始XML含大量alternative_protein：首10,000个hits合计19,942条替代蛋白记录；此前inventory只保留首个protein，不能直接用于蛋白归属。已启动collect_partial_protein_mappings.py，会话95717；为所有符合筛选条件的目标/诱饵肽序列恢复42份XML中的所有protein和alternative_protein映射，并检查num_tot_proteins。首两文件检查未发现声明数量差异。监测partial_assessment/protein_mapping_progress.json，完成文件protein_mapping_complete.json及eligible_peptide_all_protein_mappings.csv.gz。不要重复启动。

下一步：完成共享肽映射、明确蛋白分组与蛋白层错误率限制；核查报告离子理论质量及通道对应，执行有质量指标的TMT定量及归一化敏感性比较，再按两条PDO、两批次分别报告7天CBZ20对7天DMSO效应。独立重复未证实，不制造p值。仍只做本地处理，停止下载有效；独立报告尚未完成。

## 最新续接（2026-12-22，本地转换全部完成）

优先级最高：停止下载仍有效；以下历史下载/修复安排均已取消，不得恢复。42/42分级已完成全谱图mzML转换与XML解析：共1,621,573张谱图，其中1,462,549张MS2。转换会话65909已收取、退出0，不需重启。

scripts/audit_partial_scoring.py已完成，会话45079退出0；结果partial_assessment/scoring_audit_complete.json。共有1,228,080个rank1记录（谱图标识计数相同），其中245,751带诱饵标记。这不是最终FDR。1,107,460组rank1/rank2比较中996,517组rank1评分较高、110,943组评分相同、0组较低，支持WeightedEvalue排序方向为高分优先，但需要处理并列候选、目标诱饵竞争和多电荷扫描后才能计算过滤阈值。不能直接把rank1目标记录称可靠鉴定。尚未验证蛋白层FDR，也未得到表达逆转结论。

scripts/extract_local_reporter_windows.py正在运行，会话61673。依次读取42个mzML并解码base64/zlib的浮点数组，检查数组长度、有限数值、非负强度、扫描唯一性及数量一致，缓存120–136 m/z范围内全部MS2质心峰，保存results/organoid/reporter_windows/*.npz和extraction_status.json。首个文件已完成34,777张MS2、907,182个窗口质心峰。此步骤不设TMT通道匹配阈值，不作同位素校正或归一化，仅保存实际峰数据，不能称为蛋白定量。后续监测此会话及状态，不重复启动。

下一步：窗口缓存完成后，核对本地原文参数与样本表、处理评分并列及竞争、估计PSM和蛋白层错误率，再建立有明确质量指标的TMT定量。缺乏批次试剂同位素校正矩阵、蛋白歧义映射或独立重复证明时，需要具体说明限制，不编造参数、显著性或药物效应。最终交付仍是独立类器官Markdown，功能终点为生长/增殖；尚未完成终稿。

## 最新执行进展（2026-12-22）

用户最新授权：仅使用未损坏部分继续本地分析，不等待完整下载。此前停止下载的要求继续有效，不恢复下载、不启动旧自动任务。新脚本scripts/convert_partial_raw.py对已筛选42分级执行实际全谱图转换与mzML解析，复用首个试转换文件，产物partial_mzml/conversion_status.json。转换失败分级排除；通过后仍需FDR鉴定和报告离子定量，不能把初筛189条当最终可靠鉴定。结果限定不完整分级探索性分析，候选未覆盖不解释为阴性。下一步完成此转换并检查MS2数组及扫描对应，建立经质量控制的药物/对照定量；不要求等待损坏文件补齐。

用户最新安排：先做现有完整子集的可用性/候选覆盖评估，补齐后再做后面的药物效应、逆转及功能整合。42/42分级已通过完整XML解析与RAW元数据读取（第一批22、第二批20），结果partial_assessment/validation_complete.json。尚非全扫描质谱质量保证。已启动inventory_partial_hits.py，会话42172，逐分级提取候选肽谱匹配、目标诱饵标记、评分、扫描号和电荷至*.unfiltered.csv.gz；进度hit_inventory_progress.json，完成hit_inventory_complete.json。未经FDR过滤的结果不能称蛋白检出或候选覆盖。下一步核实JUMP WeightedEvalue评分方向/竞争策略、制定可追溯PSM与蛋白过滤，再映射组织候选报告覆盖。重下载50152并行保留，不重复启动。

最新用户指示：先用完整文件评估部分数据可行性，不必等待全部重下载。已启动scripts/assess_partial_inputs.py（会话75592），重下载50152继续、不重复启动。初步配对盘点：batch1有22/48、batch2有20/48个RAW与pepXML均未发现服务器错误标记的分级，共42/96。不是已验证完整，也不是42个生物学样本。脚本逐一完整XML解析及RAW元数据读取；results/organoid/partial_assessment/fraction_availability.csv已生成，validation_progress.json动态记录，结束生成validation_complete.json。RAW元数据读取只验证头部/访问，不保证所有扫描完好。

部分数据路线下一步：等待验证→记录可用分级→确认JUMP评分与目标诱饵竞争、蛋白推断方法→可靠鉴定后映射416组织候选→提取并验证报告离子覆盖和重复一致性，决定哪些蛋白可支持探索性比较。未经FDR过滤搜索命中不可作为检出率，不能声称目前已覆盖多少候选。验证通过后仅对完整子集推进分析，报告缺失分级限制，未检出不等于阴性。新修复数据完成后可追加并作敏感性比较。

2026-12-22约11:47：全量错误正文扫描完成，193中61文件有污染，涉及15,684,628,389字节。已启动scripts/repair_downloads.py，会话50152，3线程、4MiB HTTP范围分块校验；206、Content-Range、块长度及错误正文检查通过才写入validated.part，不沿用原始断点。新文件保存原数据目录/repaired/，原件不覆盖。监测repaired/repair_status.json；完成仍需XML/RAW结构验证，不能直接等同最终可用。当前正在下载，不重复启动。

最高优先级更新：2026-12-22约11:36发现数据内容污染，不能再称193文件内容完整！Chen_PDAC_f05.1.pepXML第906745原始行的PeptideEvalue属性夹入<Error><Code>ConnectionClosedException及Premature end of Content-Length服务器错误正文。不是普通XML转义，禁止通过删除片段修复科学数据。此前SHA256仅为本地记录一致，没有远端权威hash，大小一致亦不足以证明传输正确。scripts/scan_transfer_corruption.py正在全量扫描（会话37895），结果results/organoid/transfer_content_audit.json。已发现多个RAW含同类错误，例如Chen_PDAC_f17、f15、f40、f14和pdac_b2_f27。必须停止下游定量，先修复传输；现有组织结果不受影响。

下一步：等待扫描结束确定污染文件清单，保留污染原件用于追溯；对受影响文件重新从零或逐块可靠下载。旧download_full_organoid.py用curl续传且只凭大小收尾，不能原样恢复污染文件；新下载必须检查HTTP状态、Content-Range、每段长度、嵌入错误正文，失败块不提交，不把错误响应续接入科学文件。重新完成后再做全量内容扫描和XML/RAW解析验证，并生成新的校验清单。更新主报告对“下载完成”的表述，不能沿用旧PASS证明内容质量。

最新异常：会话47055已退出，前4个pepXML审计完成，第5个文件解析遇到invalid token（跳过声明后的906744行42列）。下一步先定位具体字符及上下文；文件hash已复核，可能是源文件XML转义问题。只能做有记录的解析兼容处理，不能静默恢复丢弃PSM。当前无正在运行的定量或审计任务。

用户已重新授权运行并自行下载缺少的公开高内涵数据。稳定版ThermoRawFileParser1.4.5位于tools/ThermoRawFileParser-1.4.5，已成功执行首个Chen_PDAC_f01.raw转换，0 errors/0 warnings，38639扫描。产物results/organoid/pilot_mzml/Chen_PDAC_f01.mzML（329884934字节）和元数据JSON。尚未批量转换其余RAW，须先验证报告离子与搜索扫描对应及质量过滤。

已安装项目内python_dependencies/pypdf并读取mmc1.pdf为provenance/organoid_resources/mmc1_text.txt。补充文档共16页，检索命中的Dead属于患者临床结局，不是类器官死亡率。原文支持的功能终点包括MIP面积、Ki67以及线粒体膜电位；均不能直接当作细胞死亡率。原文数据可用性声明仅明确PRIDE质谱存储，额外信息可联系作者索取；目前尚未找到公开逐孔高内涵原始表。不要擅自发邮件。

当前正在运行scripts/audit_pepxml.py，会话47055，审计96个鉴定文件的评分、诱饵标签和分析记录。不要重复启动。进度文件results/organoid/pepxml_audit_progress.json，结束生成pepxml_audit_complete.json。第一文件33735 spectrum_query、126178 hits、52192诱饵标签hits（包括多候选，不能由此直接估计最终FDR）。需要检查hit_rank和目标诱饵竞争，再确定可信PSM及蛋白过滤；不得把现有命中清单当蛋白定量。

下一步：检查该审计输出，定位官方JUMP过滤/定量文档，验证首个mzML报告离子提取和PSM扫描对应。公共高内涵检索继续进行；若仅能获得图和作者报告，需标为外部定性/图示证据，不伪造原始死亡率。主Markdown需同步更新。以下旧记录保留供追溯，其中“无定量任务运行”等状态已被本节取代。

更新时间：2026-12-22，本轮自动任务。

已完成：读取最新研究设计；193个文件独立SHA256全量复核PASS；36通道样本表已提取。已从Europe PMC取得完整JATS原文，保存provenance/organoid_resources/europepmc_fulltext.xml。公开补充材料索引解析为supplement_links.json：mmc1.pdf为Figures S1–S8和Tables S1/S2，mmc2.xlsx为体细胞突变，mmc3.xlsx为Wnt通路基因表。该索引没有明确列出完整蛋白定量矩阵，不能把突变表视作蛋白组。

已取得JUMPSuite/JUMP官方README与ThermoRawFileParser发布元数据。后者latest目前指向v2.0.0-dev，尚未下载或安装，不应默认用开发版处理正式数据。常规Program Files目录没有明显ProteoWizard/FragPipe目录，仍需检查其他工具路径或便携版本。JUMP官方说明建议bash/Conda环境，Windows兼容路径需核实。

下一步：获取mmc1.pdf及其他补充材料核实TMT重复、参考通道、定量参数和药效原始读数；检查JUMP手册和可用稳定版RAW转换工具，确定可追溯定量流程。公开pepXML为JUMP搜索结果，并含畸形XML编码声明；读取脚本仅跳过首行，原件未改。不要未经目标诱饵FDR/蛋白推断和报告离子定量就将搜索命中当可靠蛋白矩阵。目前没有类器官差异结果，没有正在运行的质谱转换/定量任务。
