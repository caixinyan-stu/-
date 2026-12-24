"""Detect embedded transfer error bodies; matching local hashes is insufficient."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
data=root.parent/'LCMS_蛋白组数据'/'03_胰腺癌类器官_PXD031663'
files=json.loads((data/'PRIDE_files.json').read_text(encoding='utf-8'))
records=[]
needles=[b'<Error><Code>',b'ConnectionClosedException',b'Premature end of Content-Length']
for item in files:
 path=data/item['fileName'];hits=[];offset=0;tail=b''
 with path.open('rb') as f:
  while block:=f.read(8*1024*1024):
   buf=tail+block
   for needle in needles:
    start=0
    while (pos:=buf.find(needle,start))>=0:
     hit=offset-len(tail)+pos
     if not any(x['offset']==hit and x['marker']==needle.decode() for x in hits):hits.append({'offset':hit,'marker':needle.decode()})
     start=pos+len(needle)
   offset+=len(block);tail=buf[-256:]
 if hits:print('CORRUPT',path.name,hits,flush=True)
 records.append({'file':path.name,'bytes':path.stat().st_size,'embedded_error_markers':hits})
 (root/'results/organoid/transfer_content_audit.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print('COMPLETE',len(records),'files;',sum(bool(x['embedded_error_markers']) for x in records),'with error markers',flush=True)
