"""Re-fetch affected files into separate outputs using validated HTTP ranges.
Never overwrite originals. Invalid/partial response bodies are never committed.
"""
from pathlib import Path
import requests,json,time,hashlib
from concurrent.futures import ThreadPoolExecutor,as_completed
from threading import Lock
from datetime import datetime,timezone
root=Path(__file__).resolve().parents[1]
data=root.parent/'LCMS_蛋白组数据'/'03_胰腺癌类器官_PXD031663'
out=data/'repaired';out.mkdir(exist_ok=True)
audit=json.loads((root/'results/organoid/transfer_content_audit.json').read_text())
assert len(audit)==193
bad={x['file'] for x in audit if x['embedded_error_markers']}
items=[x for x in json.loads((data/'PRIDE_files.json').read_text(encoding='utf-8')) if x['fileName'] in bad]
lock=Lock();state={};chunk_size=4*1024*1024
def record(name,**kw):
 with lock:
  state.setdefault(name,{}).update(kw)
  p=out/'repair_status.json';tmp=p.with_suffix('.tmp')
  tmp.write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),'total_files':len(items),'files':state},indent=2));tmp.replace(p)
def run(item):
 name=item['fileName'];size=item['fileSizeBytes'];dest=out/name;partial=out/(name+'.validated.part')
 url=next(x['value'] for x in item['publicFileLocations'] if x['value'].startswith('ftp://ftp.pride.ebi.ac.uk/')).replace('ftp://','https://',1)
 # Only this script writes validated.part; pre-existing original .part is never used.
 start=partial.stat().st_size if partial.exists() else 0
 assert start<=size and (start%chunk_size==0 or start==size)
 record(name,status='downloading',downloaded=start,expected=size)
 session=requests.Session()
 with partial.open('ab') as f:
  while start<size:
   end=min(start+chunk_size,size)-1
   for attempt in range(8):
    try:
     with session.get(url,headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity','Cache-Control':'no-cache'},timeout=(30,120),stream=True) as r:
      if r.status_code!=206:raise ValueError(f'Expected206 got {r.status_code}')
      if r.headers.get('Content-Range')!=f'bytes {start}-{end}/{size}':raise ValueError('Unexpected Content-Range '+str(r.headers.get('Content-Range')))
      body=bytearray()
      for block in r.iter_content(128*1024):
       body.extend(block)
       if len(body)>end-start+1:raise ValueError('Oversized response')
      if len(body)!=end-start+1:raise ValueError('Truncated response')
      if any(x in body for x in [b'<Error><Code>',b'ConnectionClosedException',b'Premature end of Content-Length']):raise ValueError('Embedded server error')
     break
    except Exception as e:
     record(name,last_error=str(e),attempt=attempt+1)
     if attempt==7:raise
     time.sleep(min(5*(attempt+1),30))
   f.write(body);f.flush();start=end+1
   record(name,downloaded=start)
 digest=hashlib.sha256()
 with partial.open('rb') as f:
  for block in iter(lambda:f.read(8*1024*1024),b''):digest.update(block)
 # Preserves original corrupted file; downstream must explicitly use repaired copy.
 partial.replace(dest)
 record(name,status='range_validated',sha256=digest.hexdigest(),output=str(dest))
 print('REPAIRED',name,flush=True)
with ThreadPoolExecutor(max_workers=3) as pool:
 futures={pool.submit(run,item):item['fileName'] for item in items}
 for future in as_completed(futures):
  name=futures[future]
  try:future.result()
  except Exception as e:record(name,status='failed',error=str(e));print('FAILED',name,str(e),flush=True)
print('Repair pass finished; inspect status and run structural validation before analysis.',flush=True)
