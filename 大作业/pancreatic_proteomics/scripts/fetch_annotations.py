"""Fetch official public documentation and a dated Reactome pathway snapshot."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import requests

root=Path(__file__).resolve().parents[1]/'provenance'
root.mkdir(exist_ok=True)
sources={
    'fragpipe_output_documentation.html':'https://fragpipe.nesvilab.org/docs/tutorial_fragpipe_outputs.html',
    'ReactomePathways.gmt.zip':'https://reactome.org/download/current/ReactomePathways.gmt.zip',
}
manifest=[]
for name,url in sources.items():
    r=requests.get(url,timeout=90)
    r.raise_for_status()
    if name.endswith('.zip') and not r.content.startswith(b'PK'):
        raise ValueError('Response is not a ZIP archive')
    (root/name).write_bytes(r.content)
    manifest.append({'file':name,'url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat(),
                     'bytes':len(r.content),'sha256':hashlib.sha256(r.content).hexdigest()})
    print(name,len(r.content),flush=True)
(root/'annotation_download_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
