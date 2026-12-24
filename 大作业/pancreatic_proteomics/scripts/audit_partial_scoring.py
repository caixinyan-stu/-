"""Local diagnostics only; no validated identifications or drug effects inferred."""
from pathlib import Path
import json
import pandas as pd
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
out=root/'results/organoid/partial_assessment'
state=json.loads((root/'results/organoid/partial_mzml/conversion_status.json').read_text())
records=[]
for path in sorted(out.glob('*.unfiltered.csv.gz')):
    df=pd.read_csv(path)
    top=df[df['rank']==1].copy()
    pairs=df[df['rank']==2].merge(top[['spectrum','WeightedEvalue']],on='spectrum',suffixes=('_second','_top'))
    rec={'file':path.name,'batch':str(df.batch.iloc[0]),'fraction':int(df.fraction.iloc[0]),'hits':len(df),'top_rows':len(top),'top_spectra':top.spectrum.nunique(),
         'top_decoys':int(top.is_decoy.sum()),'rank_comparisons':len(pairs),'top_score_greater':int((pairs.WeightedEvalue_top>pairs.WeightedEvalue_second).sum()),
         'top_score_equal':int((pairs.WeightedEvalue_top==pairs.WeightedEvalue_second).sum()),'top_score_lower':int((pairs.WeightedEvalue_top<pairs.WeightedEvalue_second).sum()),
         'charge_counts':{str(k):int(v) for k,v in top.charge.value_counts().items()},
         'mass_ppm_quantiles':(top.massdiff/top.calculated_mass*1e6).quantile([0,.01,.1,.5,.9,.99,1]).to_dict(),
         'terminal_counts':{str(k):int(v) for k,v in top.num_tol_term.value_counts().items()}}
    records.append(rec)
    (out/'scoring_audit_progress.json').write_text(json.dumps(records,indent=2))
    print(path.name,len(top),flush=True)

first=next(x for x in state['files'].values() if x['status']=='parsed')
samples=[]
for _,el in ET.iterparse(first['mzml'],events=['end']):
    if el.tag.split('}')[-1]!='spectrum':continue
    cvs=[dict(c.attrib) for c in el.iter() if c.tag.split('}')[-1]=='cvParam']
    if any(c.get('accession')=='MS:1000511' and c.get('value')=='2' for c in cvs):
        samples.append({'attributes':dict(el.attrib),'cvParams':cvs})
    el.clear()
    if len(samples)==3:break
result={'conversion_files':len(state['files']),'conversion_parsed':sum(x['status']=='parsed' for x in state['files'].values()),
        'spectra':sum(x.get('spectra',0) for x in state['files'].values()),'ms2':sum(x.get('ms2',0) for x in state['files'].values()),
        'files':records,'example_ms2_metadata':samples,'interpretation':'Diagnostics only. Rank agreement is empirical evidence, not independent validation of search-score calibration.'}
(out/'scoring_audit_complete.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ('files','example_ms2_metadata')}),flush=True)
