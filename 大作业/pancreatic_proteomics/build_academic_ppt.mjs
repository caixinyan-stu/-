import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const root = 'D:/浏览器下载/人工课堂学习/大作业';
const out = path.join(root, '大作业汇报ppt_学术修订版.pptx');
const draft = path.join(root, 'pancreatic_proteomics', 'ppt_build');
await fs.mkdir(draft, {recursive:true});
const ppt = Presentation.create({slideSize:{width:1280,height:720}});
const C={navy:'#17324D', ink:'#1E293B', muted:'#5A6C7C', teal:'#168A9B', pale:'#E9F5F6', gray:'#EEF2F5', white:'#FFFFFF', orange:'#CB6B43', red:'#B24A42'};
const FONT='Microsoft YaHei';
function rect(s,x,y,w,h,fill,r=0,line='none'){return s.shapes.add({geometry:r?'roundRect':'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:line,width:line==='none'?0:1},borderRadius:r||undefined});}
function txt(s,t,x,y,w,h,size=20,color=C.ink,bold=false,align='left',name='Body'){let z=s.shapes.add({geometry:'textbox',name,position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});z.text=t;z.text.style={fontFamily:FONT,fontSize:`${size}pt`,color,bold,alignment:align,verticalAlignment:'middle',wrap:true};z.text.insets=0;return z;}
function base(title,section,source=''){let s=ppt.slides.add();s.background.fill=C.white;rect(s,0,0,1280,9,C.teal);txt(s,section.toUpperCase(),64,27,600,24,10,C.teal,true);txt(s,title,64,57,1140,60,29,C.navy,true,'left','Title');rect(s,64,124,1150,2,C.gray);if(source)txt(s,source,64,672,1060,28,9,C.muted,false,'left','Source');txt(s,String(ppt.slides.items.length).padStart(2,'0'),1160,673,50,25,10,C.muted,false,'right','Page');return s;}
function line(s,x,y,w,color=C.gray,h=1){rect(s,x,y,w,h,color);}
async function img(s,p,x,y,w,h){const b=await fs.readFile(p);s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:'image/png',alt:path.basename(p),fit:'contain',position:{left:x,top:y,width:w,height:h}});}
function box(s,x,y,w,h,head,body,accent=C.teal){rect(s,x,y,w,h,C.white,10,C.gray);rect(s,x,y,8,h,accent);txt(s,head,x+24,y+19,w-48,36,19,C.navy,true);txt(s,body,x+24,y+66,w-48,h-82,16,C.ink);}
function note(s,n,src){s.speakerNotes.text=`讲述提示：${n}\n来源：${src}`;}
// 1 cover: original deck's empty cover completed in an academic style.
{
 let s=ppt.slides.add();s.background.fill=C.navy;rect(s,0,0,24,720,C.teal);txt(s,'胰腺癌类器官药物响应的蛋白质组学分析',76,165,970,145,38,C.white,true,'left','Title');txt(s,'组织候选筛选、CBZ 处理后的变化及证据边界',78,330,880,54,21,'#D8EEF0');line(s,78,423,1040,'#5C8898',2);txt(s,'课程大作业汇报  ·  基于两篇公开质谱数据的二次分析',78,455,930,45,18,C.white);txt(s,'Cao 等，Cell 2021  ｜  Cutrona 等，iScience 2024',78,640,950,25,12,'#BED9E0');note(s,'先提出两层问题：组织中哪些蛋白异常，以及药物处理后这些候选在类器官中如何变化。','Cao et al., Cell 2021; Cutrona et al., iScience 2024');
}
// 2 corrected background
{
 let s=base('胰腺癌早期识别困难，仍需寻找可检验的分子线索','研究背景','图源：原PPT中的 Nemours KidsHealth 胰腺解剖示意；背景措辞依据 Cao 等，Cell 2021');
 await img(s,path.join(root,'pancreatic_proteomics/ppt_assets/original_s2_2.png'),70,170,490,410);
 box(s,610,170,575,160,'疾病背景','胰腺导管腺癌（PDAC）是胰腺外分泌系统常见的恶性肿瘤，早期症状常不典型。');
 box(s,610,350,575,170,'诊断难点','小病灶可能难以发现；现有影像与 CA19-9 各有适用范围，不能用单一检查排除早期 PDAC。');
 txt(s,'本研究聚焦蛋白质组候选与药物响应，不评价临床筛查性能。',610,554,575,56,17,C.teal,true);
 note(s,'原稿将深部解剖位置说成早期发现困难的重要原因过于单一；删去未经核对的中国2022年发病率数据。','原PPT；Cao et al., Cell 2021');
}
// 3 significance
{
 let s=base('类器官可用于研究药物响应，但临床获益仍需验证','研究意义','图源：原PPT引用 Driehuis 等，PNAS 2019；本研究的药物实验见 Cutrona 等，iScience 2024');
 await img(s,path.join(root,'pancreatic_proteomics/ppt_assets/original_s4_2.png'),70,164,490,372);
 txt(s,'患者来源类器官（PDO）明场图像',74,548,470,30,14,C.muted);
 box(s,600,170,575,165,'组织差异','配对肿瘤与癌旁组织比较，确定与 PDAC 状态相关的候选蛋白。');
 box(s,600,355,575,165,'药物扰动','比较同一类器官模型的 CBZ 与 DMSO，观察候选蛋白的药后相对变化。');
 txt(s,'价值：提出可在独立类器官和功能实验中继续检验的假设。',600,549,575,55,18,C.teal,true);
 note(s,'把原稿“药筛可找到适合患者的化疗药物、延长生存期”改为研究用途；本作业没有患者用药或生存结局。','Driehuis et al., PNAS 2019; Cutrona et al., iScience 2024');
}
// 4 research question
{
 let s=base('研究问题：组织异常蛋白在 CBZ 处理后如何变化？','研究问题','本研究分析设计；两套数据来自不同患者和实验系统，不拼接绝对丰度');
 txt(s,'问题 1',84,173,160,38,17,C.teal,true);txt(s,'PDAC 相对配对癌旁：哪些蛋白升高或降低？',84,214,1090,45,23,C.navy,true);
 line(s,84,279,1085);txt(s,'问题 2',84,304,160,38,17,C.teal,true);txt(s,'这些候选在 PDM24 / PDM30 中经 CBZ 处理后是否变化？',84,345,1100,55,23,C.navy,true);
 line(s,84,415,1085);txt(s,'优先筛选规则',84,441,240,38,17,C.teal,true);txt(s,'组织升高→药后降低；组织降低→药后升高',84,483,1090,54,23,C.navy,true);
 rect(s,84,574,1090,56,C.pale,8);txt(s,'“方向相反”仅用于排序，不等于恢复正常、直接靶点或因果机制。',104,586,1050,31,16,C.ink);
 note(s,'说明缺少正常类器官对照，因此只能做药物对照比较。','本研究分析设计，详见中文论文方法部分');
}
// 5 source table
{
 let s=base('两篇公开研究提供组织比较与类器官药物扰动数据','数据来源','Cao 等，Cell 2021；Cutrona 等，iScience 2024；PRIDE PXD031663');
 const rows=[['数据','组织蛋白质组','类器官蛋白质组'],['来源','CPTAC PDAC；Cao 等','PRIDE PXD031663；Cutrona 等'],['对象','64 对 PDAC / 配对癌旁','PDM24、PDM30；两批 TMTpro'],['本次比较','癌组织 − 癌旁（配对）','7 天 CBZ_20 / 7 天 DMSO'],['可用规模','7,997 个受测蛋白特征','42 个完整 RAW / pepXML 配对分级'],['数据角色','定义肿瘤相关候选','评估候选药后相对丰度']];
 const t=s.tables.add({rows:rows.length,columns:3,left:74,top:174,width:1130,height:402,values:rows,columnWidths:[220,420,490]});
 t.borders.assign({style:'solid',fill:'#CAD6DE',width:1});
 for(let r=0;r<rows.length;r++)for(let c=0;c<3;c++){let a=t.getCell(r,c);a.fill=r===0?C.navy:(r%2?C.white:'#F5F8FA');a.text.style={fontFamily:FONT,fontSize:r===0?'17pt':'15pt',bold:r===0||c===0,color:r===0?C.white:C.ink};}
 txt(s,'癌旁组织不等于完全健康胰腺；42 个分级是技术组分，不是 42 个独立样本。',82,600,1100,43,16,C.red,true);
 note(s,'组织矩阵另有身份不能确认的非肿瘤列，未做健康正常组间比较。','中文论文方法2.1–2.2；两篇原文');
}
// 6 method flow
{
 let s=base('分析流程：两套数据各自比较，再按候选基因整合','数据与方法','分析阈值与流程：中文论文方法；结果文件均来自本地脚本');
 const steps=[['组织质控','64 对样本匹配\n缺失值与配对覆盖'],['组织差异','limma 配对模型\nBH FDR < 0.05；|log₂FC| ≥ 1'],['类器官质控','完整性审计\n42 个可用分级'],['TMT 相对定量','PSM 筛选、严格肽映射\n报告离子比值与批次校正'],['整合解释','两批方向一致性\n组织方向相反及原文表型']];
 steps.forEach((a,i)=>{let x=48+i*245;rect(s,x,210,218,230,C.white,10,C.gray);rect(s,x,210,218,12,i<2?C.navy:C.teal);txt(s,String(i+1).padStart(2,'0'),x+18,244,60,30,14,C.teal,true);txt(s,a[0],x+18,286,190,40,18,C.navy,true);txt(s,a[1],x+18,341,190,80,14,C.ink);if(i<4)txt(s,'→',x+220,296,25,48,25,C.teal,true);});
 rect(s,90,500,1090,85,C.pale,8);txt(s,'关键原则',108,514,160,33,17,C.navy,true);txt(s,'不把组织与类器官的绝对丰度直接合并；不把技术分级当生物学重复。',108,548,1050,33,16,C.ink);
 note(s,'TMT比值先在PSM层求出，按肽序列中位数汇总，再做批次内背景中心校正。','中文论文方法2.3–2.5');
}
// 7 tissue volcano
{
 let s=base('64 对组织中筛出 416 个差异候选蛋白','主要结果 · 组织','图：本研究组织差异分析；Cao 等，Cell 2021；阈值 FDR < 0.05 且 |log₂FC| ≥ 1');
 await img(s,path.join(root,'pancreatic_proteomics/figures/03_volcano.png'),62,150,730,475);
 txt(s,'7,997',850,190,335,70,42,C.navy,true);txt(s,'受测蛋白特征',850,265,335,35,18,C.muted);
 txt(s,'143 ↑',850,350,335,55,32,C.orange,true);txt(s,'癌组织升高',850,405,335,32,17,C.muted);
 txt(s,'273 ↓',850,470,335,55,32,C.teal,true);txt(s,'癌组织降低',850,525,335,32,17,C.muted);
 note(s,'配对差值进入limma稳健经验贝叶斯模型，BH校正。图中红蓝点分别表示显著升高和降低。','本地结果 all_tested_proteins_with_robustness.csv；Cao et al., Cell 2021');
}
// 8 coverage
{
 let s=base('416 个组织候选中，80 个获得类器官两批方向支持','主要结果 · 覆盖','本地结果：candidate_two_batch_summary_EXPLORATORY.csv；计数单位见下方');
 const stages=[['组织候选',416],['严格层可定量',146],['至少一模型两批可比较',126],['两批方向支持',80],['组织方向相反',36]];
 stages.forEach((d,i)=>{let y=170+i*90;txt(s,d[0],74,y,310,32,17,C.ink,i===0);rect(s,402,y,Math.max(45,d[1]/416*630),34,i<3?C.navy:C.teal,4);txt(s,String(d[1]),1045,y,130,35,19,C.navy,true);});
 line(s,72,621,1100);txt(s,'80 和 36 为去重基因数；对应 124 和 44 条“候选×模型”描述性记录。',74,633,1100,27,14,C.muted);
 note(s,'126个不同候选至少一模型可做两批比较；124条记录涉及80个基因；44条方向相反涉及36个基因。','本地 comparison_summary.json；中文论文结果3.2–3.3');
}
// 9 candidate figure
{
 let s=base('部分候选在 CBZ 后呈现与组织差异相反的变化','主要结果 · 候选','图：本研究基于42个可用分级；倍数为两批中心校正几何平均，仅作探索性描述');
 await img(s,path.join(root,'pancreatic_proteomics/figures/10_organoid_candidate_drug_changes.png'),38,146,1202,465);
 txt(s,'例如：PDM30 的 PLOD2 为 0.395×；PDM24 的 CRABP2 为 0.231×、ALDH1A1 为 3.729×。',64,616,1135,43,15,C.navy,true);
 note(s,'图中还显示PIGR在两个模型均下降，PLOD2在PDM30下降幅度大于PDM24。这不是蛋白层统计显著性。','本地 candidate_two_batch_summary_EXPLORATORY.csv；中文论文图4');
}
// 10 functional context
{
 let s=base('原文生长表型为蛋白变化提供背景，尚不能证明因果','主要结果 · 功能背景','Cutrona 等，iScience 2024；原文报告 MIP 面积与 Ki67；本研究未重算逐孔图像');
 box(s,75,178,550,180,'PDM30：较高响应','原文显示 CBZ 处理后类器官最大投影面积（MIP）下降，Ki67 增殖信号随剂量下降。',C.teal);
 box(s,655,178,550,180,'PDM24：较低响应','原文将其描述为较低响应模型；不能只凭某个蛋白变化幅度判定药效强弱。',C.orange);
 rect(s,75,395,1130,170,C.pale,10);txt(s,'本研究可并列观察的信号',100,420,1080,33,18,C.navy,true);txt(s,'PDM30 中 PLOD2、PIGR、P4HA1 药后下降；这些变化与生长受影响同时出现，但没有逐孔配对相关分析或基因干预。',100,468,1070,75,17,C.ink);
 txt(s,'剂量提醒：本次蛋白组通道为 CBZ 20 μmol/L；原文单剂量高内涵筛查约 30 μmol/L。',82,590,1110,55,15,C.red,true);
 note(s,'不报告死亡率或精确抑制率，因为没有逐孔原始表；也不说蛋白导致生长抑制。','Cutrona et al., iScience 2024；中文论文结果3.4');
}
// 11 reliability
{
 let s=base('组织差异较稳健；类器官蛋白结果仍属于探索性','结果是否可信','组织稳健性和类器官质量控制：中文论文结果3.1–3.4与讨论');
 const rr=[['证据环节','支持点','主要限制'],['组织差异','64 对配对；BH 校正；覆盖率敏感性分析','癌旁含多种细胞，非健康正常胰腺'],['类器官数据','42 个 RAW/pepXML 分级通过结构检查；两批方向核对','原始文件有缺失；未验证蛋白层 FDR'],['蛋白变化','严格肽映射；多肽段与参数敏感性筛选','缺少独立生物学重复与完整同位素校正'],['生长表型','原文报告 MIP、Ki67 变化','未取得逐孔表；剂量与本次质谱不完全一致']];
 const t=s.tables.add({rows:rr.length,columns:3,left:64,top:169,width:1150,height:406,values:rr,columnWidths:[185,485,480]});t.borders.assign({style:'solid',fill:'#CAD6DE',width:1});for(let r=0;r<rr.length;r++)for(let c=0;c<3;c++){let a=t.getCell(r,c);a.fill=r===0?C.navy:(r%2?C.white:'#F5F8FA');a.text.style={fontFamily:FONT,fontSize:r===0?'16pt':'14pt',bold:r===0||c===0,color:r===0?C.white:C.ink};}
 txt(s,'因此：可报告“描述性变化”和“后续验证优先级”，不能报告已确证药物靶点。',70,604,1135,53,17,C.red,true);
 note(s,'42是技术分级，不是独立重复；PSM层q值不代表蛋白层FDR。','中文论文讨论与局限');
}
// 12 conclusion and limitations
{
 let s=base('结论：得到可验证的药物响应候选，机制仍待实验确认','结论与局限','Cao 等，Cell 2021；Cutrona 等，iScience 2024；本研究二次分析');
 txt(s,'本研究回答了什么',75,173,510,38,19,C.teal,true);txt(s,'416 个组织差异候选中，80 个在类器官有两批描述性方向支持；36 个在至少一模型中与组织方向相反。',75,218,510,130,20,C.navy,true);
 line(s,640,170,1,C.gray,420);txt(s,'尚不能回答什么',675,173,510,38,19,C.orange,true);txt(s,'不能确定健康基线、直接结合靶点、蛋白变化对增殖的因果作用，也不能据此预测患者生存获益。',675,218,510,130,20,C.navy,true);
 rect(s,75,419,1110,135,C.pale,10);txt(s,'下一步验证',100,441,300,34,18,C.navy,true);txt(s,'完整质谱与独立类器官复核 → 同剂量 MIP / Ki67 测量 → 蛋白敲低、过表达与救援实验',100,485,1060,46,17,C.ink);
 txt(s,'主要参考：Cao et al. Cell (2021), DOI: 10.1016/j.cell.2021.08.023；Cutrona et al. iScience (2024), DOI: 10.1016/j.isci.2024.110289',74,589,1130,45,11,C.muted);
 txt(s,'AI 使用：协助代码、图表和文稿整理；数值以本地结果表核对，机制判断保留为假设。',74,638,1130,28,11,C.muted);
 note(s,'结尾强调优先验证PLOD2、PIGR等，但不能把方向相反直接称为治疗靶点。','中文论文结论、参考文献及AI使用说明');
}
const blob=await PresentationFile.exportPptx(ppt);await blob.save(out);
for(let i=0;i<ppt.slides.items.length;i++){const png=await ppt.export({slide:ppt.slides.items[i],format:'png',scale:0.7});await fs.writeFile(path.join(draft,`slide_${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));}
console.log(out);
