"""Recover ALL protein alternatives for eligible peptide sequences from local XML.
Shared peptides must not be silently assigned to the first reported accession.
Includes target and decoy mappings; no final protein FDR or abundance inference.
"""
from pathlib import Path
import csv,gzip,json
import pandas as pd
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
out=root/'results/organoid/partial_assessment'
data=root.parent/'LCMS_蛋白组数据/03_胰腺癌类器官_PXD031663'
scores=pd.read_csv(out/'scan_competition_PSM_q_NOT_PROTEIN_VALIDATED.csv.gz',usecols=['peptide','eligible'])
wanted=set(scores.loc[scores.eligible,'peptide']);del scores
mapping={p:set() for p in wanted};records=[]
inputs=json.loads((out/'validation_complete.json').read_text())
for row in inputs:
    if row.get('xml_parse')!='PASS' or row.get('raw_metadata_exit')!=0:continue
    selected=0;count_mismatch=0
    with (data/row['pepxml']).open('rb') as f:
        f.readline()
        for _,el in ET.iterparse(f,events=['end']):
            tag=el.tag.split('}')[-1]
            if tag=='search_hit':
                p=el.get('peptide')
                if p in wanted:
                    proteins=[el.get('protein')]+[c.get('protein') for c in el if c.tag.split('}')[-1]=='alternative_protein']
                    if len(proteins)!=int(el.get('num_tot_proteins','1')):count_mismatch+=1
                    if any(x is None for x in proteins):raise ValueError('Missing protein identifier')
                    mapping[p].update(proteins);selected+=1
                el.clear()
            elif tag=='spectrum_query':el.clear()
    records.append({'file':row['pepxml'],'matched_search_hits':selected,'declared_protein_count_mismatches':count_mismatch})
    (out/'protein_mapping_progress.json').write_text(json.dumps(records,indent=2))
    print('MAPPINGS',row['pepxml'],selected,count_mismatch,flush=True)
with gzip.open(out/'eligible_peptide_all_protein_mappings.csv.gz','wt',encoding='utf-8',newline='') as f:
    writer=csv.writer(f);writer.writerow(['peptide','n_proteins','target_count','decoy_count','proteins_json'])
    for peptide,proteins in sorted(mapping.items()):
        decoys=sum('##Decoy__' in p for p in proteins)
        writer.writerow([peptide,len(proteins),len(proteins)-decoys,decoys,json.dumps(sorted(proteins))])
result={'eligible_sequences':len(wanted),'mapped_sequences':sum(bool(v) for v in mapping.values()),
        'multiple_protein_sequences':sum(len(v)>1 for v in mapping.values()),
        'mixed_target_decoy_sequences':sum(any('##Decoy__' in p for p in v) and any('##Decoy__' not in p for p in v) for v in mapping.values()),
        'files':records,'interpretation':'Observed search-database mappings, including alternatives; not a validated protein list.'}
(out/'protein_mapping_complete.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!='files'}),flush=True)
