"""Prepare paired LC-MS/MS protein abundance inputs; no inference imputation."""
from pathlib import Path
import hashlib
import json
import platform
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / 'LCMS_蛋白组数据' / '01_02_非肿瘤对照与胰腺癌组织_CPTAC'
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)

def mean_review(value):
    """Clinical semicolon-separated pathology readings: arithmetic mean, percent."""
    values = pd.to_numeric(pd.Series(str(value).split(';')), errors='coerce')
    return values.mean()

def main():
    tumor = pd.read_csv(DATA / 'proteomics_gene_level_MD_abundance_tumor.tsv', sep='\t', index_col=0)
    normal = pd.read_csv(DATA / 'proteomics_gene_level_MD_abundance_normal.tsv', sep='\t', index_col=0)
    clinical = pd.read_csv(DATA / 'clinical_table_140.tsv', sep='\t').set_index('case_id')
    assert tumor.index.is_unique and normal.index.is_unique and clinical.index.is_unique
    assert tumor.columns.is_unique and normal.columns.is_unique
    assert set(tumor.index) == set(normal.index)
    normal = normal.reindex(tumor.index)
    assert not np.isinf(tumor.to_numpy()).any() and not np.isinf(normal.to_numpy()).any()
    ids = sorted(set(tumor.columns) & set(normal.columns) & set(clinical.index[clinical.histology_diagnosis == 'PDAC']))
    assert len(ids) == 64, f'Unexpected paired PDAC count: {len(ids)}; review selection.'
    pairs = clinical.loc[ids].copy()
    pairs['neoplastic_cellularity_mean_percent'] = pairs.Neoplastic_cellularity.map(mean_review)
    pairs['high_cellularity'] = pairs.neoplastic_cellularity_mean_percent >= 50
    pairs.to_csv(OUT / 'paired_patient_manifest.csv', encoding='utf-8-sig')
    diff = tumor[ids] - normal[ids]
    diff.index.name = 'gene'
    diff.to_csv(OUT / 'paired_differences.csv')
    geneqc = pd.DataFrame({'gene': tumor.index, 'complete_pairs': diff.notna().sum(axis=1).values,
                           'tumor_missing_fraction_paired': tumor[ids].isna().mean(axis=1).values,
                           'adjacent_missing_fraction_paired': normal[ids].isna().mean(axis=1).values})
    geneqc.to_csv(OUT / 'protein_coverage.csv', index=False)
    sample_rows = []
    for group, matrix in [('PDAC', tumor[ids]), ('Adjacent', normal[ids])]:
        for case in ids:
            x = matrix[case]
            sample_rows.append({'sample_id': f'{case}_{group}', 'patient_id': case, 'group': group,
                                'missing_fraction': x.isna().mean(), 'observed_proteins': x.notna().sum(),
                                'median_log2_abundance': x.median(), 'iqr': x.quantile(.75)-x.quantile(.25)})
    pd.DataFrame(sample_rows).to_csv(OUT / 'sample_qc.csv', index=False)
    unclassified = sorted(set(normal.columns) - set(clinical.index))
    pd.DataFrame({'sample_id': unclassified, 'status': 'unclassified_non_tumor',
                  'use_in_primary_analysis': False}).to_csv(OUT / 'unclassified_non_tumor.csv', index=False)
    inputs = []
    for name in ['proteomics_gene_level_MD_abundance_tumor.tsv', 'proteomics_gene_level_MD_abundance_normal.tsv', 'clinical_table_140.tsv']:
        path = DATA / name
        inputs.append({'path': str(path.relative_to(ROOT.parent)), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    meta = {'python': platform.python_version(), 'numpy': np.__version__, 'pandas': pd.__version__,
            'paired_patients': len(ids), 'high_cellularity_pairs': int(pairs.high_cellularity.sum()),
            'features': len(diff), 'tumor_columns': len(tumor.columns), 'normal_columns': len(normal.columns),
            'unclassified_non_tumor': unclassified, 'input_files': inputs,
            'scale': 'log2 abundance; already normalized by source pipeline; no additional transform',
            'cellularity_rule': 'Mean of all available semicolon-separated pathology estimates; percentage >=50.'}
    (OUT / 'input_audit.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in meta.items() if k not in ['input_files','unclassified_non_tumor']}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
