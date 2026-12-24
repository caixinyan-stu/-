import concurrent.futures
import urllib.request
import re

urls = [
 'https://ftp.pride.ebi.ac.uk/pride/data/archive/2024/05/PXD031663/',
 'http://www.linkedomics.org/data_download/CPTAC-PDAC/',
 'https://linkedomics.org/data_download/CPTAC-PDAC/',
 'https://pdc.cancer.gov/pdc/publications',
 'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8654574/supplementaryFiles',
 'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11269815/supplementaryFiles',
 'https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id=PMC8654574',
 'https://pmc.ncbi.nlm.nih.gov/utils/oa/oa.fcgi?id=PMC8654574',
]

def inspect(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r:
            data = r.read(180000)
            if data.startswith(b'PK'):
                return url, 'ZIP archive available'
            text = data.decode(errors='replace')
            if 'PXD031663' in url:
                return url, '\n'.join(line for line in text.splitlines() if not any(ext in line for ext in ['.raw','.pepXML']))[-12000:]
            return url, text[:18000]
    except Exception as exc:
        return url,str(exc)

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    for url,result in pool.map(inspect, urls):
        print(url, result, sep='\n', flush=True)
