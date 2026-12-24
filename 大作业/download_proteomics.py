from pathlib import Path
from urllib.request import Request, urlopen
import csv
import json
import re
import time

ROOT = Path(__file__).resolve().parent / 'LCMS_蛋白组数据'
ROOT.mkdir(exist_ok=True)

def fetch(url):
    error = None
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=90) as response:
                return response.read()
        except Exception as exc:
            error = exc
            time.sleep(2)
    raise error

def save(url, path):
    data = fetch(url)
    if path.suffix == '.xlsx' and not data.startswith(b'PK'):
        raise ValueError(f'Expected XLSX but received different content: {url}')
    if path.suffix == '.pdf' and not data.startswith(b'%PDF'):
        raise ValueError(f'Expected PDF but received different content: {url}')
    path.write_bytes(data)
    print(f'SAVED {path.name} {len(data)} bytes', flush=True)

org = ROOT / '03_胰腺癌类器官_PXD031663'
org.mkdir(exist_ok=True)
metadata = fetch('https://www.ebi.ac.uk/pride/ws/archive/v2/projects/PXD031663')
(org / 'PRIDE_project.json').write_bytes(metadata)
files = []
for page_number in range(20):
    batch = json.loads(fetch(f'https://www.ebi.ac.uk/pride/ws/archive/v2/projects/PXD031663/files?page={page_number}&pageSize=100'))
    if not batch:
        break
    files.extend(batch)
    if len(batch) < 100:
        break
(org / 'PRIDE_files.json').write_text(json.dumps(files, ensure_ascii=False, indent=2), encoding='utf-8')
with (org / 'PRIDE_file_manifest.csv').open('w', newline='', encoding='utf-8-sig') as handle:
    writer = csv.writer(handle)
    writer.writerow(['file_name', 'size_bytes', 'category', 'https_url'])
    for item in files:
        ftp = next((x['value'] for x in item['publicFileLocations'] if x['value'].startswith('ftp://')), '')
        url = ftp.replace('ftp://', 'https://', 1)
        writer.writerow([item['fileName'], item['fileSizeBytes'], item['fileCategory']['value'], url])
        if not item['fileName'].lower().endswith(('.raw', '.pepxml', '.mzml', '.mgf')):
            print('RESULT_CANDIDATE', item['fileName'], item['fileSizeBytes'], flush=True)
            if item['fileSizeBytes'] < 150_000_000:
                save(url, org / item['fileName'])
print('PRIDE_TOTAL', len(files), sum(x['fileSizeBytes'] for x in files), flush=True)

tissue = ROOT / '01_02_非肿瘤对照与胰腺癌组织_CPTAC'
tissue.mkdir(exist_ok=True)
page = fetch('https://pmc.ncbi.nlm.nih.gov/articles/PMC8654574/').decode()
(tissue / 'article_source.html').write_text(page, encoding='utf-8')
for name in ['TableS1', 'TableS3']:
    filename = f'NIHMS1757663-supplement-{name}.xlsx'
    try:
        save(f'https://pmc.ncbi.nlm.nih.gov/articles/instance/8654574/bin/{filename}', tissue / filename)
    except Exception as exc:
        print('DOWNLOAD_FAILED', filename, str(exc), flush=True)
for match in re.findall(r'.{0,160}(?:PDC\d{6}|cptac-data-portal|Data availability|data availability).{0,400}', page):
    print('TISSUE_DATA_LINK', match, flush=True)
try:
    save('https://pmc.ncbi.nlm.nih.gov/articles/instance/11269815/bin/mmc1.pdf', org / 'Supplemental_methods_and_sample_information.pdf')
except Exception as exc:
    print('DOWNLOAD_FAILED', 'organoid_supplement', str(exc), flush=True)
