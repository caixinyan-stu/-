from pathlib import Path
import requests,json,zipfile,io
root=Path(__file__).resolve().parents[1]
out=root/'provenance'/'organoid_resources';out.mkdir(exist_ok=True)
urls={
 'supplementaryFiles.zip':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11269815/supplementaryFiles',
 'jump_manual.md':'https://raw.githubusercontent.com/JUMPSuite/JUMP/master/manual.md',
 'parser_releases.json':'https://api.github.com/repos/CompOmics/ThermoRawFileParser/releases',
 'parser_readme.md':'https://raw.githubusercontent.com/CompOmics/ThermoRawFileParser/master/README.md',
}
logs=[]
for name,url in urls.items():
 try:
  r=requests.get(url,timeout=90);r.raise_for_status()
  if name.endswith('.zip'):assert r.content.startswith(b'PK'),'not ZIP'
  (out/name).write_bytes(r.content)
  logs.append({'file':name,'url':url,'bytes':len(r.content)})
  print(name,len(r.content),flush=True)
  if name.endswith('.zip'):
   with zipfile.ZipFile(io.BytesIO(r.content)) as z:
    for n in z.namelist():
     if Path(n).suffix.lower() in ['.pdf','.xlsx','.csv','.txt']:
      (out/Path(n).name).write_bytes(z.read(n))
    print(z.namelist(),flush=True)
 except Exception as e:logs.append({'file':name,'error':str(e)});print(name,str(e),flush=True)
(out/'supplement_fetch_log.json').write_text(json.dumps(logs,indent=2),encoding='utf-8')
