"""Provisional exact UniProt matches, NOT validated identification/quantification."""
from pathlib import Path
import json,requests,pandas as pd
root=Path(__file__).resolve().parents[1];out=root/'results/organoid/partial_assessment'
mapping=root/'provenance/uniprot_reviewed_human.tsv'
if not mapping.exists():
 url='https://rest.uniprot.org/uniprotkb/stream'
 params={'query':'(organism_id:9606) AND (reviewed:true)','format':'tsv','fields':'accession,gene_primary'}
 r=requests.get(url,params=params,timeout=120);r.raise_for_status();mapping.write_bytes(r.content)
 (mapping.with_suffix('.source.json')).write_text(json.dumps({'url':r.url,'note':'Current reviewed human primary-gene mapping; historical/unreviewed entries may be unmapped'},indent=2))
m=pd.read_csv(mapping,sep='\t').dropna();lookup=dict(zip(m.iloc[:,0],m.iloc[:,1]))
candidate=pd.read_csv(root/'results/all_tested_proteins_with_robustness.csv')
candidate=candidate[candidate.up_candidate|candidate.down_candidate].set_index('gene')
completed=json.loads((out/'hit_inventory_progress.json').read_text())
counts={};unmapped=set()
for item in completed:
 df=pd.read_csv(out/(item['file']+'.unfiltered.csv.gz'))
 df=df[(df['rank']==1)&(~df.is_decoy)&(df.peptide.str.len()>=7)]
 df=df[(df.massdiff/df.calculated_mass*1e6).abs()<=3]
 for r in df.itertuples():
  parts=r.protein.split('|');acc=parts[1] if len(parts)>1 else r.protein
  gene=lookup.get(acc)
  if gene is None:unmapped.add(acc);continue
  if gene not in candidate.index:continue
  entry=counts.setdefault(gene,{'peptides':set(),'fractions':set(),'batches':set(),'hits':0})
  entry['peptides'].add(r.peptide);entry['fractions'].add((r.batch,r.fraction));entry['batches'].add(r.batch);entry['hits']+=1
rows=[]
for gene,x in counts.items():
 c=candidate.loc[gene]
 rows.append({'gene':gene,'tissue_log2FC':c.logFC,'tissue_FDR':c['adj.P.Val'],'unvalidated_top_rank_matches':x['hits'],
              'distinct_matched_sequences':len(x['peptides']),'matched_fractions':len(x['fractions']),
              'batches':';'.join(map(str,sorted(x['batches']))),'status':'PROVISIONAL_NOT_FDR_VALIDATED',
              'drug_effect':'NOT_COMPUTED'})
table=pd.DataFrame(rows).sort_values('unvalidated_top_rank_matches',ascending=False)
table.to_csv(out/'provisional_candidate_matches_NOT_VALIDATED.csv',index=False,encoding='utf-8-sig')
summary={'completed_fractions_in_snapshot':len(completed),'provisional_candidate_matches':len(table),
         'unmapped_accessions':len(unmapped),'limitations':'Rank1,>=7aa,abs mass error<=3ppm only; NO target-decoy FDR or protein inference. No reporter quantification. Not detection/coverage proof, no reversal claim.'}
(out/'provisional_candidate_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary));print(table.head(25).to_string(index=False))
