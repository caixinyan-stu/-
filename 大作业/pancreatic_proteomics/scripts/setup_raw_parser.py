from pathlib import Path
import requests,zipfile,io,json,hashlib
root=Path(__file__).resolve().parents[1]
out=root/'tools'/'ThermoRawFileParser-1.4.5';out.mkdir(parents=True,exist_ok=True)
url='https://github.com/CompOmics/ThermoRawFileParser/releases/download/v1.4.5/ThermoRawFileParser1.4.5.zip'
r=requests.get(url,timeout=120);r.raise_for_status()
with zipfile.ZipFile(io.BytesIO(r.content)) as z:
 for member in z.infolist():
  target=(out/member.filename).resolve()
  assert target.is_relative_to(out.resolve())
 z.extractall(out)
(out/'download_provenance.json').write_text(json.dumps({'url':url,'sha256':hashlib.sha256(r.content).hexdigest()},indent=2))
print('Stable parser extracted:',out,flush=True)
