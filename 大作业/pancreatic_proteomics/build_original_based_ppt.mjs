import fs from 'node:fs/promises';
import path from 'node:path';
import {Presentation,PresentationFile} from '@oai/artifact-tool';

// Rebuilds the user's five-slide source deck with all authored content retained,
// then appends the approved analysis modules. The original PPTX is left intact.
const ROOT='D:/浏览器下载/人工课堂学习/大作业';
const OUT=path.join(ROOT,'大作业汇报ppt_原稿美化及方法详解版.pptx');
const BUILD=path.join(ROOT,'pancreatic_proteomics','ppt_original_based_build');
await fs.mkdir(BUILD,{recursive:true});
const p=Presentation.create({slideSize:{width:1280,height:720}});
const C={navy:'#17324D',teal:'#168A9B',ink:'#223344',muted:'#596D7C',pale:'#E9F5F6',light:'#F5F8FA',gray:'#D7E1E7',white:'#FFFFFF',orange:'#C96339',red:'#A54137',blue:'#3D6E9B'};
const FONT='Microsoft YaHei';
const NONE={style:'solid',fill:'none',width:0};
function rect(s,x,y,w,h,fill,r=0,stroke='none'){return s.shapes.add({geometry:r?'roundRect':'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:stroke,width:stroke==='none'?0:1},borderRadius:r||undefined});}
function text(s,v,x,y,w,h,sz=18,col=C.ink,bold=false,name='Body',align='left'){let a=s.shapes.add({geometry:'textbox',name,position:{left:x,top:y,width:w,height:h},fill:'none',line:NONE});a.text=v;a.text.style={fontFamily:FONT,fontSize:`${sz}pt`,color:col,bold,alignment:align,verticalAlignment:'middle',wrap:true};a.text.insets=0;return a;}
function base(title,tag,src=''){let s=p.slides.add();s.background.fill=C.white;rect(s,0,0,1280,8,C.teal);text(s,tag,56,25,900,22,10,C.teal,true,'Section');text(s,title,56,55,1160,60,28,C.navy,true,'Title');rect(s,56,122,1164,2,C.gray);if(src)text(s,src,56,671,1110,25,9,C.muted,false,'Source');text(s,String(p.slides.items.length).padStart(2,'0'),1165,671,50,25,10,C.muted,false,'Page','right');return s;}
function line(s,x,y,w,h=1,c=C.gray){rect(s,x,y,w,h,c);}
function call(s,x,y,w,h,head,body,accent=C.teal){rect(s,x,y,w,h,C.white,8,C.gray);rect(s,x,y,8,h,accent);text(s,head,x+22,y+15,w-38,32,17,C.navy,true);text(s,body,x+22,y+58,w-42,h-72,15,C.ink);}
async function pic(s,file,x,y,w,h){let b=await fs.readFile(file);s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:'image/png',fit:'contain',alt:path.basename(file),position:{left:x,top:y,width:w,height:h}});}
function table(s,values,x,y,w,h,widths,head=15,body=14){let t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,values,columnWidths:widths});t.borders.assign({style:'solid',fill:'#CAD6DE',width:1});for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){let a=t.getCell(r,c);a.fill=r===0?C.navy:(r%2?C.white:C.light);a.text.style={fontFamily:FONT,fontSize:r===0?`${head}pt`:`${body}pt`,bold:r===0||c===0,color:r===0?C.white:C.ink};}return t;}
function notes(s,body,source){s.speakerNotes.text=`讲述提示：${body}\n资料来源：${source}`;}
const AS=path.join(ROOT,'pancreatic_proteomics','ppt_assets');
const FIG=path.join(ROOT,'pancreatic_proteomics','figures');

// Slide 1 was blank in the source. Fill its cover placeholder.
{
let s=p.slides.add();s.background.fill=C.navy;rect(s,0,0,18,720,C.teal);text(s,'胰腺癌类器官的药物响应与蛋白质组变化',74,160,1050,130,39,C.white,true,'Title');text(s,'以CYP3A5相关治疗线索和高敏感类器官PDM30为重点',76,319,1040,58,22,'#D4EAED');line(s,76,411,1080,2,'#60899A');text(s,'课程大作业汇报',76,448,600,48,19,C.white);text(s,'组织候选筛选  |  类器官CBZ处理  |  探索性蛋白质组分析',76,633,1080,35,14,'#C8DDE3');notes(s,'说明汇报重点是方法过程和PDM30的探索性结果。','原始《大作业汇报ppt.pptx》及本地分析结果');
}
// Slide 2: original research background text preserved verbatim.
{
let s=base('研究背景','原PPT内容 · 版式美化','原PPT文字与插图保留；图源：Nemours KidsHealth, https://kidshealth.org/Nemours/en/parents/pancreatitis.html');
const v='胰腺导管癌是一种起源于胰腺腺体上皮组织的恶性肿瘤，临床上表现为发病隐匿、早期无明显症状，常在晚期才被确诊。随着全球经济的快速发展和人口老龄化进程的加速，胰腺癌防控已成为全球消化系统肿瘤防治领域面临的重大挑战之一\n\n2022年中国胰腺癌的发病数和死亡数分别为11.9万例和10.6万例，标化发病率和标化死亡率分别为4.4/10万和3.9/10万。\n\n并且与其他恶性肿瘤相比，胰腺癌预后差，生存率普遍低于其他癌种。';
text(s,v,62,158,660,465,17,C.ink,false,'Original background');await pic(s,path.join(AS,'original_s2_2.png'),745,171,455,370);text(s,'图1 胰腺解剖位置示意图',752,560,440,30,13,C.navy,true);text(s,'胰腺位于胃后方、腹腔深部，前方被胃及肠道遮挡；该解剖特点是胰腺癌早期不易被发现的重要原因。',752,594,440,54,10,C.muted);notes(s,'此页文字按原PPT保留。发病率数字的原始统计出处请在最终提交前补齐。','原始《大作业汇报ppt.pptx》');
}
// Slide 3: original table and subtitle preserved verbatim.
{
let s=base('研究背景','原PPT内容 · 版式美化','原PPT表格与文字保留');text(s,'且当前缺乏对其早期检测的手段',62,143,1110,45,22,C.navy,true,'Original subtitle');
const rows=[['检测手段','存在的局限'],['B 超','胰腺位置深，易受胃肠道气体遮挡，微小病灶难以识别'],['X 光','分辨率有限，无法区分胰腺软组织内的早期微小肿瘤'],['普通 CT','早期病灶常和正常胰腺密度接近，缺乏特征征象而易漏诊'],['胰腺专用增强 CT','微小早期病灶仍可能漏诊，碘造影剂存在过敏及造影剂肾病风险'],['标志物','现状与局限'],['CA19‑9（糖类抗原 19‑9）','临床最常用，多用于确诊后监测疗效、复发；早期 PDAC 时常升高不明显；一部分 Lewis 抗原阴性人群本身就不分泌 CA19‑9（假阴性）；胆道梗阻、胰腺炎等良性病也会升高（假阳性），指南不推荐单独拿来做早期筛查']];
table(s,rows,65,208,1140,431,[270,870],14,12.5);notes(s,'此表逐字保留原PPT。普通X线不属于当前胰腺癌常规筛查方法，答辩时宜把它作为一般影像局限的例子，不要称作指南推荐检查。','原始《大作业汇报ppt.pptx》');
}
// Slide 4: research significance text and image preserved verbatim.
{
let s=base('研究意义','原PPT内容 · 文字不改','图源：Driehuis E, et al. PNAS. 2019;116:26580–26590');
const v='在化疗前一般需要病理确认，优先 EUS 穿刺活检。可以使用穿刺组织构建胰腺癌类器官，再使用胰腺癌类器官进行药筛可以找到适合患者的患者的化疗药物，延长患者的生存期。';
rect(s,58,171,603,300,C.pale,8);text(s,v,84,192,550,256,21,C.navy,false,'Original significance');await pic(s,path.join(AS,'original_s4_2.png'),703,162,490,374);text(s,'图2 胰腺导管腺癌患者来源类器官（PDO）明场显微镜图像，显示三维球形类器官形态。',701,559,495,65,12,C.muted);notes(s,'研究意义的原始文字保持不变。后续新页将明确本次分析尚无患者生存获益的直接证据。','原始《大作业汇报ppt.pptx》；Driehuis et al., PNAS 2019');
}
// Slide 5: blank source slide becomes the approved research question.
{
let s=base('研究问题：CYP3A5抑制后，高敏感类器官的蛋白如何变化？','研究问题','Zhou 等，Nature Cancer 2023；Cutrona 等，iScience 2024；本研究二次分析');
call(s,64,166,350,235,'临床问题','新辅助化疗后仍可出现耐药细胞状态；需要寻找新的治疗线索。',C.navy);call(s,465,166,350,235,'文献线索','前序研究报告CYP3A相关耐药表型；第二篇文章在PDO中研究CYP3A5抑制。',C.teal);call(s,866,166,350,235,'本次问题','聚焦高敏感PDM30：CBZ处理后哪些肿瘤相关候选蛋白发生变化？',C.orange);
rect(s,68,450,1145,135,C.pale,8);text(s,'研究定位',91,468,250,30,17,C.navy,true);text(s,'这是一项公开数据的探索性二次分析。我们寻找后续可验证的蛋白线索，不用蛋白变化直接证明药物靶点或临床疗效。',91,511,1090,58,17,C.ink);notes(s,'Nature Cancer论文也使用了患者样本和类器官，不表述为此前只在二维细胞中做过；摘要使用CYP3A家族术语。','Zhou et al. Nature Cancer 2023, DOI 10.1038/s43018-023-00628-6；Cutrona et al. iScience 2024');
}
// Slide 6: data sources
{
let s=base('两篇文章各解决一个问题：组织差异与药后响应','数据与方法 1/7','Cao 等，Cell 2021；Cutrona 等，iScience 2024；类器官质谱PRIDE PXD031663');
table(s,[['数据','第一篇：组织','第二篇：类器官'],['比较对象','PDAC癌组织 vs 同患者癌旁组织','PDM30：7天CBZ_20 vs 7天DMSO'],['定量基础','CPTAC基因层蛋白丰度矩阵','LC-MS/MS；TMTpro 18通道报告离子'],['本次角色','筛出肿瘤相关候选和组织方向','观察高敏感模型药后相对变化'],['不能直接合并的原因','患者组织，细胞组成复杂','体外三维培养与药物处理']],66,177,1146,348,[175,475,496],15,15);
rect(s,66,564,1146,66,C.pale,8);text(s,'整合方式：两套数据各自完成比较，再按基因符号对接；不跨研究比较绝对丰度。',87,579,1100,38,17,C.navy,true);notes(s,'先明确组织候选和类器官药物响应属于不同问题。','中文论文方法2.1–2.2');
}
// Slide 7: matching patients in tissue
{
let s=base('组织配对：每位患者的癌组织只与自己的癌旁比较','数据与方法 2/7','本地组织分析：CPTAC临床表、癌组织与非肿瘤组织蛋白矩阵');
text(s,'输入',70,166,240,31,15,C.teal,true);text(s,'癌组织矩阵 + 非肿瘤矩阵 + 临床表',70,205,520,43,20,C.navy,true);
call(s,70,278,330,200,'① 编号匹配','提取患者编号，建立同一患者的癌组织与癌旁组织对应关系。');call(s,475,278,330,200,'② 组织学核对','只保留明确记录为PDAC的癌组织及其配对癌旁。');call(s,880,278,330,200,'③ 完成配对','得到64对患者样本；身份不明确的非肿瘤列不进入主分析。');
rect(s,72,533,1134,85,C.pale,8);text(s,'患者 A：癌组织 A − 癌旁 A     患者 B：癌组织 B − 癌旁 B     ……     共 64 对',94,552,1090,40,18,C.navy,true);notes(s,'64对是分析单位。不能拿癌组织A与另一患者的癌旁B相减。癌旁不等于健康正常胰腺。','中文论文方法2.1、2.3');
}
// Slide 8: tissue processing and statistics
{
let s=base('组织分析：先算配对差值，再筛选差异蛋白','数据与方法 3/7','本地组织分析：prepare_tissue.py、analyze_limma.R、summarize_tissue.py');
const steps=[['数据检查','基因与样本编号、缺失值、无穷值'],['覆盖筛选','至少45/64对有完整观测；不为检验补缺失'],['配对变化','log₂丰度(癌) − log₂丰度(癌旁)'],['统计检验','limma稳健经验贝叶斯；BH校正'],['候选阈值','FDR < 0.05 且 |log₂FC| ≥ 1']];
steps.forEach((d,i)=>{let y=159+i*88;rect(s,69,y,1110,69,i%2?C.white:C.light,7,C.gray);rect(s,69,y,9,69,i<3?C.navy:C.teal);text(s,String(i+1).padStart(2,'0'),92,y+15,56,35,16,C.teal,true);text(s,d[0],154,y+12,238,40,18,C.navy,true);text(s,d[1],405,y+10,750,47,17,C.ink);});
text(s,'7997个蛋白特征进入主检验。稳健性另用80%覆盖阈值、Wilcoxon和自助重采样检查。',73,614,1112,42,15,C.muted);notes(s,'原始矩阵已是log2尺度，不重复对数转换。PCA作图可以填补，但差异检验不使用填补值。','中文论文方法2.3；组织分析脚本');
}
// Slide 9: organoid data audit
{
let s=base('类器官数据先做完整性审计，只使用42个可用分级','数据与方法 4/7','PRIDE PXD031663；本地transfer_content_audit.json及processing_status.md');
text(s,'原项目',67,165,280,35,16,C.teal,true);text(s,'96个RAW分级 + 96个pepXML搜索结果',67,207,930,45,23,C.navy,true);
call(s,66,292,350,215,'文件结构检查','检查RAW与pepXML是否能完整解析；排除嵌入服务器错误文本的损坏文件。',C.navy);call(s,465,292,350,215,'可用配对','只有RAW和对应pepXML都通过检查，才保留该技术分级。',C.teal);call(s,864,292,350,215,'最终输入','批次1保留22个，批次2保留20个，共42个配对分级。',C.orange);
rect(s,68,555,1138,66,C.pale,8);text(s,'一个分级是混合标记肽段的技术组分，不是一名患者，也不是一次独立生物学重复。',89,569,1080,43,17,C.navy,true);notes(s,'不要把42解释成42个生物学重复。只用本地完整分级，不补下载损坏文件。','中文论文方法2.2、结果3.2');
}
// Slide 10: TMT channel comparison
{
let s=base('PDM30配对比较：同批次、同模型、同时间的两个TMT通道','数据与方法 5/7','PXD031663样本表；中文论文方法2.4');
text(s,'PDM30：处理7天',73,168,600,42,21,C.navy,true);text(s,'两个批次分别计算一次药物／对照比值',73,216,850,39,17,C.muted);
['批次 1','批次 2'].forEach((b,i)=>{let y=293+i*145;rect(s,70,y,1120,110,C.light,8,C.gray);text(s,b,89,y+26,155,42,18,C.navy,true);rect(s,253,y+20,305,65,C.pale,7);text(s,'CBZ_20  ·  134C',273,y+33,270,39,19,C.teal,true);text(s,'÷',592,y+30,50,45,22,C.muted,true);rect(s,676,y+20,305,65,'#DDEAF2',7);text(s,'DMSO  ·  134N',695,y+33,270,39,19,C.navy,true);text(s,'→ 比值',1009,y+31,155,43,17,C.navy,true);});
text(s,'本次质谱比较是CBZ单药处理相对DMSO；不能直接当作与化疗联用的蛋白组实验。',74,603,1100,48,16,C.red,true);notes(s,'通道比值方向为CBZ/DMSO，即CBZ报告离子强度除以DMSO报告离子强度。','中文论文方法2.4');
}
// Slide 11: actual quantification
{
let s=base('质谱定量：从报告离子峰强度到候选蛋白倍数','数据与方法 6/7','本地脚本extract_local_reporter_windows.py及compare_candidate_reporters.py');
const st=[['谱图质量','PSM探索性q ≤ 0.01；排除目标／诱饵混合序列'],['峰提取','MS2中134N与134C报告离子，主分析±5 ppm'],['谱图比值','仅两峰都有唯一正强度时算log₂(CBZ/DMSO)'],['肽段汇总','同批次、同模型、同肽序列的PSM比值取中位数'],['蛋白汇总','严格映射肽段 → 批次背景中心校正 → 候选中位数']];
st.forEach((a,i)=>{let y=159+i*91;rect(s,66,y,1138,74,C.white,7,C.gray);rect(s,66,y,7,74,i<2?C.navy:C.teal);text(s,String(i+1),89,y+19,40,35,16,C.teal,true);text(s,a[0],144,y+15,215,40,17,C.navy,true);text(s,a[1],365,y+9,810,55,16,C.ink);});
notes(s,'无峰、多峰、零强度不填补。q值属于PSM层，不可称为蛋白层FDR。','中文论文方法2.4');
}
// Slide 12: two-batch integration and selection
{
let s=base('两批结果怎样合成，并判断候选是否值得展示','数据与方法 7/7','本地candidate_two_batch_summary_EXPLORATORY.csv；中文论文方法2.4–2.5');
call(s,67,171,354,229,'批次内校正','每批、每模型以合格肽段比值的中位数作背景中心校正。',C.navy);call(s,462,171,354,229,'两批方向检查','要求每批至少2条肽序列；两批方向一致；归一化与峰容差检查后方向稳定。',C.teal);call(s,857,171,354,229,'合成倍数','对两批校正log₂比值取平均，再用2的幂还原为CBZ/DMSO倍数。',C.orange);
rect(s,70,450,1134,138,C.pale,8);text(s,'与组织候选对接',91,469,420,35,18,C.navy,true);text(s,'按基因符号匹配；若“组织升高、药后降低”或“组织降低、药后升高”，记为方向相反。该规则用于优先排序，不代表恢复健康或机制已证实。',91,511,1084,69,17,C.ink);notes(s,'只有两批描述性支持的蛋白进入重点展示。两套数据不拼接绝对丰度。','中文论文方法2.4–2.5');
}
// Slide 13: tissue result
{
let s=base('组织分析筛出416个肿瘤相关候选','主要结果 · 组织','本地03_volcano.png；64对PDAC/癌旁，FDR < 0.05且|log₂FC| ≥ 1');await pic(s,path.join(FIG,'03_volcano.png'),55,153,750,474);text(s,'7,997',843,176,340,64,40,C.navy,true);text(s,'受测蛋白特征',844,236,330,37,17,C.muted);text(s,'143 ↑',843,325,330,61,33,C.orange,true);text(s,'癌组织升高',844,386,330,30,16,C.muted);text(s,'273 ↓',843,465,330,61,33,C.teal,true);text(s,'癌组织降低',844,525,330,30,16,C.muted);notes(s,'本页只说明类器官分析候选从何而来，不把全部组织候选都放入后续展示。','本地all_tested_proteins_with_robustness.csv；Cao et al. Cell 2021');
}
// Slide 14: PDM30 count funnel
{
let s=base('PDM30中，59条候选记录获得两批方向支持','主要结果 · 高敏感类器官','本地candidate_two_batch_summary_EXPLORATORY.csv；仅PDM30，不展示PDM24');
const rr=[['组织候选',416],['严格层有定量肽段（任一模型）',146],['PDM30两批可比较',126],['PDM30方向支持',59],['PDM30与组织方向相反',19],['方向相反且变化≥1.5倍',7]];
rr.forEach((a,i)=>{let y=165+i*78;text(s,a[0],70,y,410,40,16,C.ink,i===0);rect(s,480,y+5,Math.max(40,a[1]/416*588),30,i<3?C.navy:C.teal,4);text(s,String(a[1]),1089,y,100,40,19,C.navy,true);});
text(s,'这里的“记录”对应PDM30中的候选基因；筛选属于探索性描述，不代表蛋白层显著性。',72,638,1115,28,13,C.muted);notes(s,'PDM30可比较126条、方向支持59条，其中19条与组织方向相反，7条达到1.5倍变化。','本地candidate_two_batch_summary_EXPLORATORY.csv');
}
// Slide 15: focused PDM30 chart, editable shape bars
{
let s=base('PDM30中值得后续核查的药后变化','主要结果 · PDM30','本地candidate_two_batch_summary_EXPLORATORY.csv；两批中心校正CBZ/DMSO倍数');
const vals=[['PLOD2',0.395,18,15,'组织升高'],['PIGR',0.639,18,15,'组织升高'],['TNS4',0.655,14,8,'组织升高'],['P4HA1',0.665,27,25,'组织升高'],['SEC11C',1.681,3,5,'组织降低']];
text(s,'候选',70,161,205,31,14,C.muted,true);text(s,'相对DMSO的倍数',323,161,480,31,14,C.muted,true);text(s,'组织方向',872,161,160,31,14,C.muted,true);text(s,'两批肽段',1052,161,160,31,14,C.muted,true);
vals.forEach((a,i)=>{let y=212+i*78;line(s,69,y+62,1135);text(s,a[0],76,y+9,202,43,21,C.navy,true);let w=Math.min(290,Math.abs(Math.log2(a[1]))*190);rect(s,560-(a[1]<1?w:0),y+15,w,30,a[1]<1?C.teal:C.orange,3);line(s,560,y+3,1,56,C.navy);text(s,a[1].toFixed(3)+'×',755,y+9,108,43,19,a[1]<1?C.teal:C.orange,true);text(s,a[4],873,y+8,140,44,15,C.ink);text(s,`${a[2]}/${a[3]}`,1067,y+8,120,44,16,C.ink);});
text(s,'竖线为1×；左为药后降低，右为药后升高。条长按|log₂倍数|绘制，仅展示方向相反的实例。',73,619,1090,34,14,C.muted);notes(s,'PLOD2有较多肽段且药后下降；不要直接推断它是CYP3A5通路成员或CBZ结合靶点。','本地candidate_two_batch_summary_EXPLORATORY.csv');
}
// Slide 16: CYP3A5 interpretation carefully separated
{
let s=base('CYP3A5是文献驱动的研究线索，候选蛋白仍需验证关系','主要结果 · 机制线索','Zhou 等，Nature Cancer 2023；Cutrona 等，iScience 2024；本地组织结果表');
call(s,65,171,353,272,'文献证据','Nature Cancer报道CYP3A表达的耐药细胞表型；iScience在PDO中研究CYP3A5抑制与药物响应。',C.navy);call(s,465,171,353,272,'本次数据','PDM30中PLOD2、PIGR、P4HA1等蛋白药后降低；这是CBZ处理后的关联变化。',C.teal);call(s,865,171,353,272,'尚待检验','这些蛋白是否受CYP3A5直接调节、是否参与耐药或生长抑制，需要功能实验。',C.orange);
rect(s,69,490,1137,94,C.pale,8);text(s,'特别说明：CYP3A5在组织数据中未达到本研究|log₂FC|≥1的候选阈值，因此不在416个组织候选名单里。',90,507,1095,63,16,C.navy,true);notes(s,'本地组织表中CYP3A5 log2FC约0.616、BH FDR约0.000002，但低于1的幅度阈值。Nature Cancer摘要谈CYP3A，不应混同于特定CYP3A5。','本地all_tested_proteins_with_robustness.csv；上述两篇文献');
}
// Slide 17: credibility
{
let s=base('结果可信到什么程度？组织分析较稳健，类器官结果需复核','结果是否可信','中文论文结果与讨论；本地质谱质量控制和候选结果表');
table(s,[['环节','支持证据','目前限制'],['组织比较','64对患者自身配对；BH校正；覆盖率与统计方法敏感性检查','癌旁组织含多种细胞，不能等同完全健康胰腺'],['PDM30质谱','完整RAW/pepXML分级；两批方向和肽段数核对','仅42个技术分级；部分原始文件不可用'],['定量结论','严格肽映射；报告离子峰和归一化敏感性检查','未确证蛋白层FDR；缺少独立生物学重复'],['功能联系','第二篇原文报告高敏感模型的MIP及Ki67变化','本研究未重算逐孔数据，也未做蛋白干预']],63,167,1150,415,[175,490,485],15,14);
text(s,'可报告：探索性的药后蛋白变化与优先验证名单。不能报告：已确证的CYP3A5下游机制。',70,605,1120,43,16,C.red,true);notes(s,'区分PSM层q值和蛋白层错误发现率；原文生长表型与本次质谱不是逐孔配对数据。','中文论文结果3.1–3.4与讨论');
}
// Slide 18: conclusion
{
let s=base('结论：PDM30提供了继续研究CYP3A5相关药物响应的线索','结论与局限','Cao 等，Cell 2021；Zhou 等，Nature Cancer 2023；Cutrona 等，iScience 2024');
text(s,'本次得到',71,170,500,38,19,C.teal,true);text(s,'组织比较得到416个差异候选；PDM30中59个候选有两批描述性方向支持，其中19个与组织方向相反。',71,218,500,145,20,C.navy,true);
line(s,639,165,1,386);text(s,'下一步研究',680,170,500,38,19,C.orange,true);text(s,'优先复核PLOD2、PIGR、P4HA1等变化，再用独立类器官、同条件生长增殖测量和蛋白干预实验检验机制。',680,218,500,145,20,C.navy,true);
rect(s,71,420,1138,122,C.pale,8);text(s,'结论边界',91,438,310,31,17,C.navy,true);text(s,'CBZ处理后的蛋白变化不能单独证明其为CYP3A5直接下游、化疗增敏因子或临床有效靶点。',91,482,1090,46,17,C.ink);
text(s,'参考：Cao et al. Cell 2021, 10.1016/j.cell.2021.08.023；Zhou et al. Nat Cancer 2023, 10.1038/s43018-023-00628-6；Cutrona et al. iScience 2024, 10.1016/j.isci.2024.110289',70,578,1135,45,10,C.muted);text(s,'AI使用：协助数据处理、制图与排版；数值和证据边界按本地结果表及原文核对。',70,627,1135,31,10,C.muted);notes(s,'结束时强调这是探索性研究，目的是提出可验证的新治疗线索。','本地中文论文结论与参考文献');
}

const blob=await PresentationFile.exportPptx(p);await blob.save(OUT);
for(let i=0;i<p.slides.items.length;i++){let png=await p.export({slide:p.slides.items[i],format:'png',scale:0.8});await fs.writeFile(path.join(BUILD,`slide_${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));}
console.log(OUT);
