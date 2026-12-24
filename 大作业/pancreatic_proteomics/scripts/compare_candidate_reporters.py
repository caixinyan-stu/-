"""Local exploratory candidate comparison; not a validated protein-FDR pipeline.
Uses four TMTpro reporter masses, 5 and 10 ppm sensitivity, no missing-value imputation.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]; inp=root/'results/organoid/partial_assessment'
out=root/'results/organoid/candidate_comparison';out.mkdir(exist_ok=True)
candidate=pd.read_csv(root/'results/all_tested_proteins_with_robustness.csv')
candidate=candidate[candidate.up_candidate|candidate.down_candidate].copy()
lookup_df=pd.read_csv(root/'provenance/uniprot_reviewed_human.tsv',sep='\t').dropna()
lookup=dict(zip(lookup_df.iloc[:,0],lookup_df.iloc[:,1]))
mapping=pd.read_csv(inp/'eligible_peptide_all_protein_mappings.csv.gz')
annotations=[]
for row in mapping.itertuples(index=False):
    proteins=json.loads(row.proteins_json);genes=set();unknown=[]
    for p in proteins:
        acc=p.split('|')[1] if '|' in p else p
        # Isoforms collapse to their parent accession ONLY for gene-level summaries.
        g=lookup.get(acc.split('-')[0])
        if g:genes.add(g)
        else:unknown.append(p)
    if len(genes)!=1 or row.decoy_count:continue
    annotations.append({'peptide':row.peptide,'gene':next(iter(genes)),
       'mapping_tier':'all_accessions_resolved_one_gene' if not unknown else 'one_known_gene_with_unresolved_alternatives',
       'unknown_accessions':len(unknown),'n_accessions':len(proteins)})
ann=pd.DataFrame(annotations)
ann.to_csv(out/'peptide_gene_mapping_audit.csv.gz',index=False)
psm=pd.read_csv(inp/'refined_psm_q01_targets_NOT_PROTEIN_VALIDATED.csv.gz')
state=json.loads((root/'results/organoid/reporter_windows/extraction_status.json').read_text())['files']
masses=np.array([129.137790,130.134825,134.148245,134.154565])
labels=['129C','130N','134N','134C']
records=[];qc=[]
for name,entry in state.items():
    assert entry['status']=='complete'
    subset=psm[(psm.batch==entry['batch'])&(psm.fraction==entry['fraction'])]
    with np.load(entry['path']) as cache:
        scanindex={int(s):i for i,s in enumerate(cache['scan'])}
        offsets_array=cache['offsets'];mz_array=cache['mz'];intensity_array=cache['intensity']
        absent=0
        for r in subset.itertuples(index=False):
            i=scanindex.get(r.scan)
            if i is None:absent+=1;continue
            lo,hi=offsets_array[i:i+2];mz=mz_array[lo:hi];it=intensity_array[lo:hi]
            for tolerance in (5,10):
                vals=[];errors=[];multiples=[]
                for mass in masses:
                    hits=np.flatnonzero(np.abs(mz-mass)<=mass*tolerance*1e-6)
                    multiples.append(len(hits))
                    if len(hits)==1:
                        j=hits[0];vals.append(float(it[j]));errors.append(float((mz[j]/mass-1)*1e6))
                    else:vals.append(np.nan);errors.append(np.nan)
                for model,a,b in [('PDM24',0,1),('PDM30',2,3)]:
                    valid=np.isfinite(vals[a]) and np.isfinite(vals[b]) and vals[a]>0 and vals[b]>0
                    records.append({'batch':r.batch,'fraction':r.fraction,'scan':r.scan,'peptide':r.peptide,
                        'model':model,'tolerance_ppm':tolerance,'control_intensity':vals[a],'cbz_intensity':vals[b],
                        'control_ppm_error':errors[a],'cbz_ppm_error':errors[b],
                        'log2_ratio':float(np.log2(vals[b]/vals[a])) if valid else np.nan})
        qc.append({'file':name,'psms':len(subset),'unmatched_scans':absent})
    print('QUANTIFIED',name,len(subset),absent,flush=True)
    (out/'progress.json').write_text(json.dumps(qc,indent=2))
signal=pd.DataFrame(records)
signal.to_csv(out/'psm_reporter_pairs_EXPLORATORY.csv.gz',index=False)
valid=signal.dropna(subset=['log2_ratio'])
# Median within each peptide avoids allowing repeatedly fragmented peptides extra weight.
peptides=valid.groupby(['batch','model','tolerance_ppm','peptide']).agg(
    log2_ratio=('log2_ratio','median'),n_psms=('log2_ratio','size'),
    control_intensity=('control_intensity','median'),cbz_intensity=('cbz_intensity','median')).reset_index()
# Background is ALL eligible quantified peptides, not just tissue candidate proteins.
offsets=peptides.groupby(['batch','model','tolerance_ppm']).log2_ratio.median().rename('background_median_log2_ratio').reset_index()
peptides=peptides.merge(offsets,on=['batch','model','tolerance_ppm'],validate='many_to_one')
peptides['centered_log2_ratio']=peptides.log2_ratio-peptides.background_median_log2_ratio
offsets.to_csv(out/'background_normalization_offsets.csv',index=False)
annotated=peptides.merge(ann,on='peptide',validate='many_to_one')
annotated=annotated[annotated.gene.isin(candidate.gene)]
annotated.to_csv(out/'candidate_peptide_ratios_EXPLORATORY.csv.gz',index=False)
rows=[]
for scope,frame in [('strict',annotated[annotated.mapping_tier=='all_accessions_resolved_one_gene']),('including_unresolved_alternatives',annotated)]:
    for keys,sub in frame.groupby(['gene','batch','model','tolerance_ppm']):
        gene,batch,model,tol=keys
        rows.append({'gene':gene,'batch':batch,'model':model,'tolerance_ppm':tol,'scope':scope,
            'n_peptides':len(sub),'n_psms':int(sub.n_psms.sum()),'raw_log2FC':sub.log2_ratio.median(),
            'centered_log2FC':sub.centered_log2_ratio.median(),
            'peptide_fraction_positive':float((sub.centered_log2_ratio>0).mean())})
effects=pd.DataFrame(rows).merge(candidate[['gene','logFC','adj.P.Val']],on='gene').rename(columns={'logFC':'tissue_log2FC','adj.P.Val':'tissue_FDR'})
effects.to_csv(out/'candidate_effects_by_batch_EXPLORATORY.csv',index=False,encoding='utf-8-sig')
summary=[]
for (gene,model),sub in effects[(effects.scope=='strict')&(effects.tolerance_ppm==5)].groupby(['gene','model']):
    d={int(r.batch):r for r in sub.itertuples(index=False)}
    if set(d)!={1,2}:continue
    x,y=d[1],d[2];mean=(x.centered_log2FC+y.centered_log2FC)/2
    same=x.centered_log2FC*y.centered_log2FC>0
    norm_stable=all(r.raw_log2FC*r.centered_log2FC>0 for r in (x,y))
    sens=effects[(effects.scope=='strict')&(effects.tolerance_ppm==10)&(effects.gene==gene)&(effects.model==model)]
    tol_stable=len(sens)==2 and all(float(sens[sens.batch==r.batch].centered_log2FC.iloc[0])*r.centered_log2FC>0 for r in (x,y))
    supported=min(x.n_peptides,y.n_peptides)>=2 and same and norm_stable and tol_stable
    summary.append({'gene':gene,'model':model,'batch1_centered_log2FC':x.centered_log2FC,'batch2_centered_log2FC':y.centered_log2FC,
      'mean_centered_log2FC':mean,'geometric_mean_fold_change':2**mean,'batch1_raw_log2FC':x.raw_log2FC,'batch2_raw_log2FC':y.raw_log2FC,
      'batch1_peptides':x.n_peptides,'batch2_peptides':y.n_peptides,'same_direction':same,
      'normalization_direction_stable':norm_stable,'tolerance_direction_stable':tol_stable,'descriptively_supported':supported,
      'tissue_log2FC':x.tissue_log2FC,'opposite_to_tissue':mean*x.tissue_log2FC<0,
      'direction':'increase' if mean>0 else 'decrease','absolute_mean_log2FC':abs(mean)})
summ=pd.DataFrame(summary)
summ.to_csv(out/'candidate_two_batch_summary_EXPLORATORY.csv',index=False,encoding='utf-8-sig')
audit=candidate[['gene','logFC']].copy()
audit['any_annotated_peptide']=audit.gene.isin(annotated.gene)
audit['strict_quantified_peptide']=audit.gene.isin(annotated.loc[annotated.mapping_tier=='all_accessions_resolved_one_gene','gene'])
audit['two_batch_comparison']=audit.gene.isin(summ.gene) if len(summ) else False
audit.to_csv(out/'all_416_candidate_availability.csv',index=False,encoding='utf-8-sig')
fig,axes=plt.subplots(1,2,figsize=(11,5))
for ax,model in zip(axes,['PDM24','PDM30']):
    sub=summ[summ.model==model] if len(summ) else summ
    if len(sub):ax.scatter(sub.batch1_centered_log2FC,sub.batch2_centered_log2FC,c=np.where(sub.descriptively_supported,'#007c91','#b0b0b0'),alpha=.7,s=24)
    ax.axhline(0,color='grey',lw=.7);ax.axvline(0,color='grey',lw=.7);ax.set(title=model,xlabel='Batch 1 centered log2(CBZ/DMSO)',ylabel='Batch 2 centered log2(CBZ/DMSO)')
fig.suptitle('Exploratory candidate ratios: 7-day CBZ vs DMSO');fig.tight_layout()
fig.savefig(out/'candidate_batch_agreement.png',dpi=180);plt.close(fig)
stats={'candidate_count':len(candidate),'quantified_psm_pair_rows':len(valid),'strict_candidates':int(audit.strict_quantified_peptide.sum()),
 'two_batch_candidates':int(audit.two_batch_comparison.sum()),'two_batch_gene_model_rows':len(summ),
 'descriptively_supported_rows':int(summ.descriptively_supported.sum()) if len(summ) else 0,
 'descriptively_supported_opposite_rows':int((summ.descriptively_supported&summ.opposite_to_tissue).sum()) if len(summ) else 0,
 'reporter_masses':dict(zip(labels,masses)),'qc':qc,
 'limitations':['Exploratory PSM filtering; protein-level FDR not established.','Strict mapping means all OBSERVED accessions map to one gene; no complete FASTA sequence uniqueness verification.',
 'No lot-specific isotope correction, precursor purity or reporter S/N filtering; ratio compression and low-intensity bias possible.',
 'Median centering assumes most quantified peptides do not shift; raw ratios provided for sensitivity.',
 'No biological-replicate significance tests or causality claims; descriptive direction only.']}
(out/'comparison_summary.json').write_text(json.dumps(stats,indent=2))
print(json.dumps({k:v for k,v in stats.items() if k!='qc'},indent=2),flush=True)
