"""Exploratory, conservative target-decoy PSM competition on existing searches.
NOT the authors' JUMP filter; PSM q values do not establish protein-level FDR.
Empirically verified score direction, explicit tie handling, and tied-score blocks.
No new search, no network, no final protein detection or expression claims.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parents[1]
out=root/'results/organoid/partial_assessment'
summary=[];frames=[]
for path in sorted(out.glob('*.unfiltered.csv.gz')):
    df=pd.read_csv(path)
    if df.WeightedEvalue.isna().any():raise ValueError('Missing scores')
    # One competition per acquired scan, also across alternative charge assignments.
    best=df[df.WeightedEvalue.eq(df.groupby('scan').WeightedEvalue.transform('max'))].copy()
    groups=best.groupby('scan')
    ties=groups.agg(tied_rows=('protein','size'),tied_peptides=('peptide','nunique'),
        tied_charges=('charge','nunique'),tied_proteins=('protein','nunique'),any_decoy=('is_decoy','max'))
    # Decoy wins any target/decoy tie. Deterministic representative for metadata only.
    winners=best.sort_values(['scan','is_decoy','rank','protein'],ascending=[True,False,True,True]).drop_duplicates('scan').copy()
    winners=winners.merge(ties,on='scan',validate='one_to_one')
    winners['ppm']=winners.massdiff/winners.calculated_mass*1e6
    winners['eligible']=winners.peptide.str.len().ge(7)&winners.ppm.abs().le(3)&winners.tied_peptides.eq(1)&winners.tied_charges.eq(1)
    # Unresolved sequence/charge ties are excluded symmetrically before estimating q.
    winners['source_file']=path.name
    retain=['batch','fraction','scan','spectrum','charge','peptide','protein','is_decoy','WeightedEvalue','ppm','eligible','tied_rows','tied_peptides','tied_charges','tied_proteins','source_file']
    frames.append(winners[retain])
    summary.append({'file':path.name,'competing_scans':len(winners),'eligible_scans':int(winners.eligible.sum()),
        'ambiguous_sequence_or_charge':int((winners.tied_peptides.gt(1)|winners.tied_charges.gt(1)).sum()),
        'protein_ties':int(winners.tied_proteins.gt(1).sum())})
    print('COMPETITION',path.name,summary[-1],flush=True)
data=pd.concat(frames,ignore_index=True)
data['psm_q_exploratory']=np.nan;strata=[]
for (batch,charge),subset in data[data.eligible].groupby(['batch','charge']):
    # Count entire score-tie blocks before computing FDR; add one decoy conservatively.
    blocks=subset.groupby('WeightedEvalue').is_decoy.agg(['sum','count']).sort_index(ascending=False)
    blocks['D']=blocks['sum'].cumsum();blocks['T']=(blocks['count']-blocks['sum']).cumsum()
    fdr=(blocks['D']+1)/blocks['T'].replace(0,np.nan)
    blocks['q']=fdr.fillna(np.inf).iloc[::-1].cummin().iloc[::-1].clip(upper=1)
    data.loc[subset.index,'psm_q_exploratory']=subset.WeightedEvalue.map(blocks.q)
    passing=blocks[blocks.q.le(.01)]
    strata.append({'batch':str(batch),'charge':int(charge),'eligible_psms':len(subset),'targets':int((~subset.is_decoy).sum()),
        'decoys':int(subset.is_decoy.sum()),'score_cutoff_q01':float(passing.index.min()) if len(passing) else None})
data.to_csv(out/'scan_competition_PSM_q_NOT_PROTEIN_VALIDATED.csv.gz',index=False)
accepted=data[data.psm_q_exploratory.le(.01)&~data.is_decoy].copy()
accepted.to_csv(out/'psm_q01_targets_NOT_PROTEIN_VALIDATED.csv.gz',index=False)
result={'method':'Per-scan maximum WeightedEvalue across charge assignments; decoys win ties; ambiguous peptide/charge ties excluded; length>=7 and uncorrected absolute mass error<=3ppm; within-batch/charge tied-score blocks; q=min over weaker thresholds of (D+1)/T; exploratory PSM q only.',
    'limitations':['Not original JUMP filtering; no calibrated mass-error or isotope-error correction applied.',
       'Assumes balanced target/decoy search space; original FASTA composition needs verification.',
       'Protein assignment remains ambiguous, including alternatives in original XML. No protein-level FDR claim.',
       'Passing PSM q does not establish any protein expression change.'],
    'total_competing_scans':len(data),'eligible_scans':int(data.eligible.sum()),'q01_target_psms':len(accepted),
    'q01_target_distinct_sequences':accepted.peptide.nunique(),'strata':strata,'files':summary}
(out/'psm_competition_diagnostics.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ('files','strata')}),flush=True)
