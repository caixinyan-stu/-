"""Archive public resource responses for obtaining original quantification."""
from pathlib import Path
import requests,json
from datetime import datetime,timezone
root=Path(__file__).resolve().parents[1]
out=root/'provenance'/'organoid_resources';out.mkdir(exist_ok=True)
urls={
 'pmc_oa.xml':'https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id=PMC11269815',
 'europepmc_fulltext.xml':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11269815/fullTextXML',
 'thermo_raw_parser_release.json':'https://api.github.com/repos/compomics/ThermoRawFileParser/releases/latest',
 'jump_readme.txt':'https://raw.githubusercontent.com/JUMPSuite/JUMP/master/README.md',
}
log=[]
for name,url in urls.items():
 try:
  r=requests.get(url,timeout=45);r.raise_for_status()
  (out/name).write_bytes(r.content)
  log.append({'file':name,'url':url,'status':r.status_code,'bytes':len(r.content)})
  print(name,len(r.content),flush=True)
 except Exception as e:
  log.append({'file':name,'url':url,'error':str(e)})
(out/'fetch_log.json').write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),'resources':log},indent=2),encoding='utf-8')
