from pathlib import Path
import csv
import hashlib
import json
import zipfile

root = Path(__file__).resolve().parent / 'LCMS_蛋白组数据'
tissue = root / '01_02_非肿瘤对照与胰腺癌组织_CPTAC'
diagnostics = root / '_diagnostics'
diagnostics.mkdir(exist_ok=True)
for name in ['article_source.html','PDC_query_schema.json']:
    path = tissue / name
    if path.exists():
        path.replace(diagnostics / name)

with (tissue / 'clinical_table_140.tsv').open(encoding='utf-8-sig',newline='') as handle:
    clinical = {row['case_id']:row for row in csv.DictReader(handle,delimiter='\t')}
sample_rows = []
for group, filename in [('Tumor','proteomics_gene_level_MD_abundance_tumor.cct'),('Non-tumor control','proteomics_gene_level_MD_abundance_normal.cct')]:
    with (tissue / filename).open(encoding='utf-8-sig',newline='') as handle:
        reader=csv.reader(handle,delimiter='\t')
        header=next(reader)
        assert len(set(header[1:])) == len(header)-1
        count=0
        for row in reader:
            assert len(row)==len(header), (filename,count,len(row))
            for value in row[1:]:
                if value.strip() and value.strip().lower() not in {'na','nan','null'}:
                    float(value)
            count+=1
        print('VALIDATED',filename,count,'features',len(header)-1,'samples')
        for sample in header[1:]:
            match=clinical.get(sample)
            sample_rows.append([sample,group,filename,'yes' if match else 'no',match.get('normal_included_for_the_study','') if match else '',match.get('histology_diagnosis','') if match else '', 'Control subtype not resolved by this table' if group!='Tumor' else ''])
with (tissue / 'sample_groups.tsv').open('w',encoding='utf-8-sig',newline='') as handle:
    writer=csv.writer(handle,delimiter='\t')
    writer.writerow(['sample_id','group','source_file','clinical_case_matched','normal_included_for_the_study','case_histology_diagnosis','note'])
    writer.writerows(sample_rows)
org = root / '03_胰腺癌类器官_PXD031663'
with zipfile.ZipFile(org / 'PRIDE_sample_information.xlsx') as archive:
    assert archive.testzip() is None
    assert 'xl/workbook.xml' in archive.namelist()
print('VALIDATED PRIDE sample XLSX')
files=json.loads((org/'PRIDE_files.json').read_text(encoding='utf-8'))
assert len({x['fileName'] for x in files})==len(files)==193
print('VALIDATED PRIDE complete manifest',len(files))
with (root/'downloaded_files_sha256.tsv').open('w',encoding='utf-8-sig',newline='') as handle:
    writer=csv.writer(handle,delimiter='\t')
    writer.writerow(['relative_path','bytes','sha256'])
    for path in sorted(root.rglob('*')):
        if path.is_file() and path.name!='downloaded_files_sha256.tsv' and '_diagnostics' not in path.parts:
            data=path.read_bytes()
            writer.writerow([str(path.relative_to(root)),len(data),hashlib.sha256(data).hexdigest()])
