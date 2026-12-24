from pathlib import Path
import requests
import json
import re

ROOT = Path(__file__).resolve().parent / 'LCMS_蛋白组数据' / '01_02_非肿瘤对照与胰腺癌组织_CPTAC'
ROOT.mkdir(parents=True, exist_ok=True)
session = requests.Session()
session.headers['User-Agent'] = 'Mozilla/5.0'
urls = [
    'https://www.linkedomics.org/data_download/CPTAC-PDAC/',
    'https://linkedomics.org/data_download/CPTAC-PDAC/',
    'https://pdc.cancer.gov/pdc/publications',
    'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8654574/supplementaryFiles',
    'https://pmc.ncbi.nlm.nih.gov/articles/PMC8654574/bin/NIHMS1757663-supplement-TableS1.xlsx',
]
for url in urls:
    try:
        response = session.get(url, timeout=30)
        print('SOURCE', url, response.status_code, len(response.content), response.headers.get('Content-Type'), flush=True)
        if response.status_code != 200:
            continue
        if 'CPTAC-PDAC/' in url:
            print(response.text[:16000], flush=True)
            (ROOT / 'LinkedOmics_index.html').write_text(response.text, encoding='utf-8')
        elif 'publications' in url:
            print('\n'.join(re.findall(r'.{0,150}(?:\.js|\.xlsx|PDAC|Pancrea).{0,250}',response.text)), flush=True)
        elif response.content.startswith(b'PK'):
            filename = 'tissue_supplements.zip' if 'supplementaryFiles' in url else 'NIHMS1757663-supplement-TableS1.xlsx'
            (ROOT / filename).write_bytes(response.content)
            print('SAVED',filename,flush=True)
        else:
            print(response.text[:200],flush=True)
    except Exception as exc:
        print('FAILED',url,str(exc),flush=True)
try:
    r = session.post('https://pdc.cancer.gov/graphql', json={'query':'{__schema{queryType{fields{name}}}}'},timeout=40)
    print('PDC_SCHEMA',r.status_code,r.text[:15000],flush=True)
    (ROOT / 'PDC_query_schema.json').write_text(r.text,encoding='utf-8')
except Exception as exc:
    print('PDC_FAILED',str(exc),flush=True)
