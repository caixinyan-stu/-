"""Archive method excerpts and source URLs used to interpret the public matrices."""
from pathlib import Path
import re
import requests

root = Path(__file__).resolve().parents[1]
out = root / 'provenance'
out.mkdir(parents=True, exist_ok=True)
sources = {
    'tissue_paper': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8654574/',
    'organoid_paper': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11269815/',
    'linkedomics': 'https://linkedomics.org/data_download/CPTAC-PDAC/',
}
for name, url in sources.items():
    try:
        if name.endswith('_paper'):
            pmcid = 'PMC8654574' if name == 'tissue_paper' else 'PMC11269815'
            api_url = f'https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/{pmcid}/ascii'
            response = requests.get(api_url, timeout=40)
            response.raise_for_status()
            passages = response.json()[0]['documents'][0]['passages']
            text = '\n\n'.join(p.get('text', '') for p in passages)
            (out / f'{name}_source.txt').write_text(text, encoding='utf-8')
            selected = [p.get('text','') for p in passages if re.search(r'log.?2|normaliz|replicat|median|batch|reporter|ductal tissues',p.get('text',''),re.I)]
            (out / f'{name}_method_excerpts.txt').write_text(url + '\n' + api_url + '\n\n' + '\n\n'.join(selected),encoding='utf-8')
            print(name, 'saved', len(text), 'characters', flush=True)
            for paragraph in selected:
                if re.search(r'log.?2|normaliz|replicat', paragraph, re.I):
                    print(paragraph[:3000],flush=True)
            continue
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=40)
        response.raise_for_status()
        text = response.text
        if 'recaptcha/challengepage' in text[:4000]:
            raise ValueError('Publisher challenge page, not article content')
        (out / f'{name}.html').write_text(text, encoding='utf-8')
        paragraphs = re.findall(r'<p\b[^>]*>(.*?)</p>', text, re.S)
        selected = []
        for paragraph in paragraphs:
            clean = re.sub('<[^>]+>', ' ', paragraph)
            clean = re.sub(r'\s+', ' ', clean).strip()
            if re.search(r'log.?2|normaliz|replicat|median|batch|reporter|ductal tissues', clean, re.I):
                selected.append(clean)
        (out / f'{name}_method_excerpts.txt').write_text(url + '\n\n' + '\n\n'.join(selected), encoding='utf-8')
        print(name, 'saved', len(text), 'characters', flush=True)
        for paragraph in selected:
            if re.search(r'log.?2|normaliz|replicat', paragraph, re.I):
                print(paragraph[:2200], flush=True)
    except Exception as exc:
        print(name, 'UNVERIFIED', str(exc), flush=True)
