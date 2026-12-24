"""Validate unflagged paired fractions and inventory search metadata.
No search hit is called a detected/quantified protein until identification QC.
"""
from pathlib import Path
import json,csv,subprocess,xml.etree.ElementTree as E
from collections import Counter
root=Path(__file__).resolve().parents[1]
data=root.parent/'LCMS_蛋白组数据'/'03_胰腺癌类器官_PXD031663'
out=root/'results/organoid/partial_assessment';out.mkdir(exist_ok=True)
audit=json.loads((root/'results/organoid/transfer_content_audit.json').read_text())
bad={x['file'] for x in audit if x['embedded_error_markers']}
rows=[]
for batch,prefix in [(1,'Chen_PDAC'),(2,'pdac_b2')]:
 for fraction in range(1,49):
  stem=f'{prefix}_f{fraction:02d}'
  raw=stem+'.raw';pep=stem+'.1.pepXML'
  rows.append({'batch':batch,'fraction':fraction,'raw':raw,'pepxml':pep,
               'raw_unflagged':raw not in bad,'pepxml_unflagged':pep not in bad,
               'both_unflagged':raw not in bad and pep not in bad})
with (out/'fraction_availability.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('Availability',[(b,sum(r['both_unflagged'] for r in rows if r['batch']==b)) for b in [1,2]],flush=True)
results=[]
parser=root/'tools/ThermoRawFileParser-1.4.5/ThermoRawFileParser.exe'
for row in rows:
 if not row['both_unflagged']:continue
 record=dict(row);counts=Counter();ranks=Counter();examples=[]
 try:
  with (data/row['pepxml']).open('rb') as f:
   assert f.readline().startswith(b'<?xml')
   for _,e in E.iterparse(f,events=['end']):
    tag=e.tag.split('}')[-1]
    if tag=='search_hit':
     counts['search_hits']+=1;ranks[e.get('hit_rank')]+=1
     if len(examples)<3:
      examples.append({'attrs':e.attrib,'scores':[c.attrib for c in e if c.tag.split('}')[-1]=='search_score']})
     e.clear()
    elif tag=='spectrum_query':counts['spectrum_queries']+=1;e.clear()
  record.update(xml_parse='PASS',counts=dict(counts),ranks=dict(ranks),examples=examples)
 except Exception as exc:record.update(xml_parse='FAIL',error=str(exc))
 # Metadata-only read verifies RAW header/access, NOT all spectra.
 target=out/f"b{row['batch']}_f{row['fraction']:02d}";target.mkdir(exist_ok=True)
 try:
  proc=subprocess.run([str(parser),'-i='+str(data/row['raw']),'-o='+str(target),'-f=4','-m=0'],capture_output=True,timeout=90)
  (target/'parser.log').write_bytes(proc.stdout+proc.stderr)
  record['raw_metadata_exit']=proc.returncode
 except Exception as exc:record['raw_metadata_error']=str(exc)
 results.append(record)
 (out/'validation_progress.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
 print(row['raw'],record['xml_parse'],record.get('raw_metadata_exit'),flush=True)
(out/'validation_complete.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('Complete; metadata read is not full scan integrity or protein FDR validation.',flush=True)
