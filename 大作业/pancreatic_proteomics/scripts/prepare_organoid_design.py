"""Audit public sample annotations before any organoid differential inference."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as E
import json,csv

root=Path(__file__).resolve().parents[1]
data=root.parent/'LCMS_蛋白组数据'/'03_胰腺癌类器官_PXD031663'
out=root/'results'/'organoid';out.mkdir(exist_ok=True)
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with ZipFile(data/'PRIDE_sample_information.xlsx') as z:
    strings=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        strings=[''.join(e.itertext()) for e in E.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',ns)]
    rows=[]
    sheet=E.fromstring(z.read('xl/worksheets/sheet1.xml'))
    for row in sheet.findall('.//s:row',ns):
        cells={}
        for c in row.findall('s:c',ns):
            v=c.find('s:v',ns)
            text=v.text if v is not None else ''.join(c.find('s:is',ns).itertext()) if c.find('s:is',ns) is not None else ''
            if c.get('t')=='s':text=strings[int(text)]
            cells[c.get('r')]=text
        rows.append(cells)
(out/'sample_sheet_cells.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
samples=[]
for row in rows[5:]:
    cells={''.join(c for c in k if c.isalpha()):v for k,v in row.items()}
    for batch,col in [(1,'C'),(2,'D')]:
        samples.append({'batch':batch,'channel':cells['A'],'reporter':cells['B'],
                        'sample':cells[col],'model':cells['E'],'treatment':cells['F'],'time':cells['G']})
with (out/'sample_manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(samples[0]));writer.writeheader();writer.writerows(samples)
print('Saved',len(samples),'channel annotations')
validation=json.loads((out/'download_validation.json').read_text())
assert validation['files']==193 and validation['sha256_recheck']=='PASS'
# Read actual search metadata, without pretending PSM IDs are quantified proteins.
pep=next(data.glob('*.pepXML'))
records=[]
stream=pep.open('rb')
declaration=stream.readline()
# Deposited JUMP output has a malformed encoding declaration ("Accoding to...").
# Skip only that first declaration in the read stream; never modify source bytes.
assert declaration.startswith(b'<?xml ')
for event,element in E.iterparse(stream,events=['start']):
    tag=element.tag.split('}')[-1]
    if tag in ['msms_pipeline_analysis','msms_run_summary','search_summary','search_database','search_hit','analysis_result','search_score']:
        records.append({'tag':tag,'attributes':element.attrib})
    if len(records)>=35:break
stream.close()
(out/'pepxml_metadata_preview.json').write_text(json.dumps({'file':pep.name,'original_declaration':declaration.decode('ascii'),'reader_note':'Skipped malformed XML encoding declaration in read stream only','elements':records},indent=2),encoding='utf-8')
print('Saved actual sample sheet and identification metadata; differential analysis awaits validated quantification.')
