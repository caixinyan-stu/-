"""Convert only the structurally screened local subset. No network/downloads."""
from pathlib import Path
import subprocess,json,xml.etree.ElementTree as ET
from datetime import datetime,timezone
root=Path(__file__).resolve().parents[1]
data=root.parent/'LCMS_蛋白组数据'/'03_胰腺癌类器官_PXD031663'
out=root/'results/organoid/partial_mzml';out.mkdir(exist_ok=True)
inputs=json.loads((root/'results/organoid/partial_assessment/validation_complete.json').read_text())
inputs=[x for x in inputs if x['xml_parse']=='PASS' and x.get('raw_metadata_exit')==0]
assert len(inputs)==42
parser=root/'tools/ThermoRawFileParser-1.4.5/ThermoRawFileParser.exe'
status_path=out/'conversion_status.json'
state=json.loads(status_path.read_text())['files'] if status_path.exists() else {}
def save():
 tmp=status_path.with_suffix('.tmp')
 tmp.write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),'total':len(inputs),'files':state},indent=2));tmp.replace(status_path)
for row in inputs:
 name=row['raw'];stem=Path(name).stem
 if state.get(name,{}).get('status')=='parsed':continue
 state[name]={'status':'converting','batch':row['batch'],'fraction':row['fraction']};save()
 pilot=root/'results/organoid/pilot_mzml'/f'{stem}.mzML'
 path=pilot if pilot.exists() else out/f'{stem}.mzML'
 try:
  if path!=pilot:
   with (out/f'{stem}.log').open('wb') as log:
    proc=subprocess.run([str(parser),'-i='+str(data/name),'-o='+str(out),'-f=1','-m=0'],stdout=log,stderr=subprocess.STDOUT,timeout=1800)
   if proc.returncode!=0:raise RuntimeError(f'Parser exit {proc.returncode}')
  counts={'spectra':0,'ms2':0}
  for _,e in ET.iterparse(path,events=['end']):
   if e.tag.split('}')[-1]=='spectrum':
    counts['spectra']+=1
    for child in e:
     if child.tag.split('}')[-1]=='cvParam' and child.get('accession')=='MS:1000511' and child.get('value')=='2':counts['ms2']+=1
    e.clear()
  if counts['ms2']==0:raise ValueError('No MS2 scans')
  state[name].update(status='parsed',mzml=str(path),**counts)
  print('PARSED',name,counts,flush=True)
 except Exception as exc:
  state[name].update(status='failed',error=str(exc));print('FAILED',name,str(exc),flush=True)
 save()
print('Conversion pass complete; identification FDR and quantification still required.',flush=True)
