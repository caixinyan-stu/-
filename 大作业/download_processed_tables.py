from pathlib import Path
import csv
import hashlib
import json
import time
import requests

ROOT = Path(__file__).resolve().parent / 'LCMS_蛋白组数据'
TISSUE = ROOT / '01_02_非肿瘤对照与胰腺癌组织_CPTAC'
TISSUE.mkdir(parents=True, exist_ok=True)
session = requests.Session()
session.headers['User-Agent'] = 'Mozilla/5.0'
records = []
tasks = [
    ('proteomics_gene_level_MD_abundance_tumor.cct', 'Tumor'),
    ('proteomics_gene_level_MD_abundance_normal.cct', 'Non-tumor control'),
    ('clinical_table_140.tsv', 'Clinical annotation'),
]
sample_rows = []
for filename, group in tasks:
    url = 'https://linkedomics.org/data_download/CPTAC-PDAC/' + filename
    for attempt in range(3):
        try:
            response = session.get(url, timeout=120)
            response.raise_for_status()
            content = response.content
            if b'<html' in content[:1000].lower() or b'<!doctype' in content[:1000].lower():
                raise ValueError('Server returned HTML instead of tabular data')
            lines = content.decode('utf-8-sig').splitlines()
            rows = list(csv.reader(lines, delimiter='\t'))
            if len(rows) < 2 or len(rows[0]) < 2:
                raise ValueError('Invalid tabular file')
            (TISSUE / filename).write_bytes(content)
            record = {'filename':filename,'url':url,'bytes':len(content),'sha256':hashlib.sha256(content).hexdigest(),'rows_including_header':len(rows),'columns':len(rows[0])}
            records.append(record)
            print(json.dumps(record), flush=True)
            print('HEADER',rows[0][:12],flush=True)
            print('FIRST_ROW',rows[1][:6],flush=True)
            if filename.endswith('.cct'):
                with (TISSUE / filename.replace('.cct','.tsv')).open('w',encoding='utf-8',newline='') as handle:
                    writer = csv.writer(handle,delimiter='\t')
                    writer.writerows(rows)
                for sample in rows[0][1:]:
                    sample_rows.append([sample,group,filename,'LinkedOmics source label; normal control subtype requires original clinical annotation'])
            break
        except Exception as exc:
            print('RETRY',filename,attempt+1,str(exc),flush=True)
            if attempt == 2:
                raise
            time.sleep(2)
with (TISSUE / 'sample_groups.tsv').open('w',encoding='utf-8-sig',newline='') as handle:
    writer=csv.writer(handle,delimiter='\t')
    writer.writerow(['sample_id','group','source_file','note'])
    writer.writerows(sample_rows)
(TISSUE / 'download_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print('DONE',len(records),len(sample_rows),flush=True)
