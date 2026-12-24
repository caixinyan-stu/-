"""Independent checks on the actual paired-analysis output, not synthetic results."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from summarize_tissue import bh

root=Path(__file__).resolve().parents[1]
out=root/'results'
r=pd.read_csv(out/'all_tested_proteins_with_robustness.csv',index_col=0)
d=pd.read_csv(out/'paired_differences.csv',index_col=0).loc[r.index]
p=pd.read_csv(out/'paired_patient_manifest.csv',index_col=0)
assert len(p)==64 and p.index.is_unique and (p.histology_diagnosis=='PDAC').all()
assert d.shape==(7997,64) and r.index.is_unique
assert (r.complete_pairs>=45).all()
assert np.allclose(r['adj.P.Val'],bh(r['P.Value']),rtol=1e-10,atol=1e-14)
assert np.allclose(r.logFC,d.mean(axis=1),rtol=1e-10,atol=1e-14)
assert np.allclose(r.complete_pairs,d.notna().sum(axis=1))
assert np.isfinite(r[['logFC','P.Value','adj.P.Val','bootstrap_ci_low','bootstrap_ci_high']]).all().all()
assert r.up_candidate.equals((r['adj.P.Val']<.05)&(r.logFC>=1))
assert r.down_candidate.equals((r['adj.P.Val']<.05)&(r.logFC<=-1))
assert int(r.up_candidate.sum())==143 and int(r.down_candidate.sum())==273
for direction in ['up','down']:
    e=pd.read_csv(out/f'reactome_ora_{direction}.csv')
    assert np.allclose(e.FDR,bh(e.pvalue),rtol=1e-10,atol=1e-14)
    assert len(e)==1349 and (e.background_size==5622).all()
page=(root/'组织蛋白组_阶段报告.html').read_text(encoding='utf-8')
assert page.count('<figure>')==6
record={'status':'PASS','checks':['64 unique PDAC patient pairs','coverage and finite statistics',
        'effect equals observed-pair mean','independent BH recalculation',
        '143 up and 273 down match predeclared thresholds',
        'Reactome FDR and assay-specific background','6 embedded report figures']}
(out/'validation.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record,indent=2))
