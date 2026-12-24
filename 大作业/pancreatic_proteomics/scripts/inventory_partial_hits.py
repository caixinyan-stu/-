"""Extract search candidates for later documented identification filtering.
These are UNFILTERED matches: never report them as validated protein detection.
"""
from pathlib import Path
import csv,gzip,json,xml.etree.ElementTree as E
root=Path(__file__).resolve().parents[1]
data=root.parent/'LCMS_蛋白组数据'/'03_胰腺癌类器官_PXD031663'
out=root/'results/organoid/partial_assessment'
rows=json.loads((out/'validation_complete.json').read_text())
fields=['batch','fraction','spectrum','scan','charge','rank','peptide','protein','is_decoy','massdiff','calculated_mass','missed_cleavages','num_tol_term','WeightedEvalue','PeptideEvalue','deltacn','TagsNum']
summary=[]
for row in rows:
 if row.get('xml_parse')!='PASS' or row.get('raw_metadata_exit')!=0:continue
 dest=out/(row['pepxml']+'.unfiltered.csv.gz');count=0
 with (data/row['pepxml']).open('rb') as f,gzip.open(dest,'wt',encoding='utf-8',newline='') as output:
  f.readline();writer=csv.DictWriter(output,fieldnames=fields);writer.writeheader()
  for _,e in E.iterparse(f,events=['end']):
   if e.tag.split('}')[-1]!='spectrum_query':continue
   for h in e.iter():
    if h.tag.split('}')[-1]!='search_hit':continue
    scores={s.get('name'):s.get('value') for s in h if s.tag.split('}')[-1]=='search_score'}
    protein=h.get('protein','')
    record={'batch':row['batch'],'fraction':row['fraction'],'spectrum':e.get('spectrum'),
            'scan':e.get('start_scan'),'charge':e.get('assumed_charge'),'rank':h.get('hit_rank'),
            'peptide':h.get('peptide'),'protein':protein,'is_decoy':'##Decoy__' in protein,
            'massdiff':h.get('massdiff'),'calculated_mass':h.get('calc_neutral_pep_mass'),
            'missed_cleavages':h.get('num_missed_cleavages'),'num_tol_term':h.get('num_tol_term')}
    record.update({k:scores.get(k) for k in fields if k in ['WeightedEvalue','PeptideEvalue','deltacn','TagsNum']})
    writer.writerow(record);count+=1
   e.clear()
 summary.append({'file':row['pepxml'],'unfiltered_search_hits':count,'status':'NOT_FDR_FILTERED'})
 (out/'hit_inventory_progress.json').write_text(json.dumps(summary,indent=2))
 print(row['pepxml'],count,flush=True)
(out/'hit_inventory_complete.json').write_text(json.dumps(summary,indent=2))
