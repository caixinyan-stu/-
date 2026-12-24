"""Refine cached scan competition using complete observed protein mappings.
Diagnostic PSM q only; protein groups are observed evidence groups, not validated IDs.
"""
from pathlib import Path
from collections import defaultdict
import json
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parents[1]
out=root/'results/organoid/partial_assessment'
mapping=pd.read_csv(out/'eligible_peptide_all_protein_mappings.csv.gz')
mixed=set(mapping.loc[(mapping.target_count>0)&(mapping.decoy_count>0),'peptide'])
data=pd.read_csv(out/'scan_competition_PSM_q_NOT_PROTEIN_VALIDATED.csv.gz')
before=int(data.eligible.sum())
data['mixed_target_decoy_mapping']=data.peptide.isin(mixed)
data['eligible']=data.eligible&~data.mixed_target_decoy_mapping
data['psm_q_exploratory']=np.nan
strata=[]
for (batch,charge),sub in data[data.eligible].groupby(['batch','charge']):
    blocks=sub.groupby('WeightedEvalue').is_decoy.agg(['sum','count']).sort_index(ascending=False)
    blocks['D']=blocks['sum'].cumsum();blocks['T']=(blocks['count']-blocks['sum']).cumsum()
    blocks['q']=((blocks['D']+1)/blocks['T'].replace(0,np.nan)).fillna(np.inf).iloc[::-1].cummin().iloc[::-1].clip(upper=1)
    assert blocks.q.is_monotonic_increasing
    data.loc[sub.index,'psm_q_exploratory']=sub.WeightedEvalue.map(blocks.q)
    strata.append({'batch':str(batch),'charge':int(charge),'eligible':len(sub),'targets':int((~sub.is_decoy).sum()),'decoys':int(sub.is_decoy.sum())})
accepted=data[data.psm_q_exploratory.le(.01)&~data.is_decoy].copy()
assert not accepted.peptide.isin(mixed).any()
assert not data.duplicated(['batch','fraction','scan']).any()
data.to_csv(out/'scan_competition_refined_PSM_q_NOT_PROTEIN_VALIDATED.csv.gz',index=False)
accepted.to_csv(out/'refined_psm_q01_targets_NOT_PROTEIN_VALIDATED.csv.gz',index=False)

# Group proteins with exactly identical observed eligible peptide evidence.
# Use targets AND decoys before a q cutoff; no final FDR claim or parsimony shortcut.
eligible_peptides=set(data.loc[data.eligible,'peptide'])
protein_peptides=defaultdict(set)
for row in mapping.itertuples(index=False):
    if row.peptide not in eligible_peptides:continue
    for protein in json.loads(row.proteins_json):protein_peptides[protein].add(row.peptide)
groups=defaultdict(list)
for protein,peptides in protein_peptides.items():groups[tuple(sorted(peptides))].append(protein)
records=[];peptide_groups=defaultdict(list)
for number,(peptides,proteins) in enumerate(sorted(groups.items()),1):
    gid=f'EG{number:06d}'
    flags={'##Decoy__' in p for p in proteins}
    assert len(flags)==1
    for peptide in peptides:peptide_groups[peptide].append(gid)
    records.append({'evidence_group':gid,'is_decoy':next(iter(flags)),'n_accessions':len(proteins),
        'n_observed_sequences':len(peptides),'proteins_json':json.dumps(sorted(proteins)),
        'peptides_json':json.dumps(peptides)})
for row in records:
    row['n_group_unique_sequences']=sum(len(peptide_groups[p])==1 for p in json.loads(row['peptides_json']))
pd.DataFrame(records).to_csv(out/'observed_protein_evidence_groups_NOT_FDR_VALIDATED.csv.gz',index=False)
pd.DataFrame([{'peptide':p,'n_evidence_groups':len(g),'groups_json':json.dumps(g)} for p,g in sorted(peptide_groups.items())]).to_csv(out/'peptide_evidence_group_membership.csv.gz',index=False)
summary={'mixed_sequences_excluded':len(mixed),'eligible_before':before,'eligible_after':int(data.eligible.sum()),
    'excluded_eligible_psms':before-int(data.eligible.sum()),'q01_target_psms':len(accepted),
    'q01_target_sequences':accepted.peptide.nunique(),'observed_evidence_groups':len(records),
    'target_groups':sum(not x['is_decoy'] for x in records),'decoy_groups':sum(x['is_decoy'] for x in records),
    'groups_with_two_group_unique_sequences':sum(x['n_group_unique_sequences']>=2 for x in records),
    'strata':strata,'limitations':['PSM q remains exploratory; original database balance unverified.',
    'Evidence groups reflect observed sequences, not full FASTA uniqueness or validated protein FDR.',
    'No expression changes inferred from these identification diagnostics.']}
(out/'refined_psm_and_group_diagnostics.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2),flush=True)
