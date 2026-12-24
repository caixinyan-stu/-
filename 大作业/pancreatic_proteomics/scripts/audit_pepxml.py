"""Inventory identification evidence; not a protein quantification or FDR filter."""
from pathlib import Path
import xml.etree.ElementTree as ET
from collections import Counter
import json
root=Path(__file__).resolve().parents[1]
data=root.parent/'LCMS_蛋白组数据'/'03_胰腺癌类器官_PXD031663'
out=root/'results'/'organoid'
records=[]
for path in sorted(data.glob('*.pepXML')):
 counts=Counter();scores=Counter();examples=[];analyses=Counter()
 with path.open('rb') as f:
  first=f.readline();assert first.startswith(b'<?xml')
  for event,e in ET.iterparse(f,events=['end']):
   tag=e.tag.split('}')[-1]
   if tag=='spectrum_query':counts['spectrum_query']+=1
   elif tag=='search_hit':
    counts['hits']+=1
    protein=e.get('protein','')
    if any(w in protein.lower() for w in ['decoy','reverse','rev_']):
     counts['decoy_label_hits']+=1
     if len(examples)<4:examples.append(protein)
   elif tag=='search_score':scores[e.get('name')]+=1
   elif tag=='analysis_result':analyses[e.get('analysis')]+=1
   e.clear()
 record={'file':path.name,'counts':dict(counts),'scores':dict(scores),'analyses':dict(analyses),'decoy_examples':examples}
 records.append(record)
 (out/'pepxml_audit_progress.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(path.name,dict(counts),flush=True)
(out/'pepxml_audit_complete.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
