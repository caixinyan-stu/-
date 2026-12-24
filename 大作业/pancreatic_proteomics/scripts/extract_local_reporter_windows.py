"""Cache every MS2 centroid in 120--136 m/z for subsequent TMT quantification.
This is lossless window extraction, NOT identification or protein quantification.
No downloads, peak matching tolerance, normalization or isotope correction here.
"""
from pathlib import Path
import base64,json,zlib
import xml.etree.ElementTree as ET
from datetime import datetime,timezone
import numpy as np

root=Path(__file__).resolve().parents[1]
source=root/'results/organoid/partial_mzml/conversion_status.json'
out=root/'results/organoid/reporter_windows';out.mkdir(exist_ok=True)
inputs=json.loads(source.read_text())['files']
status_path=out/'extraction_status.json'
state=json.loads(status_path.read_text())['files'] if status_path.exists() else {}
def save():
    tmp=status_path.with_suffix('.tmp')
    tmp.write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),'files':state,'window_mz':[120,136],
        'purpose':'Raw MS2 centroid cache only; no validated protein quantities.'},indent=2))
    tmp.replace(status_path)

for name,entry in inputs.items():
    if entry['status']!='parsed':continue
    if state.get(name,{}).get('status')=='complete':continue
    state[name]={'status':'extracting','batch':entry['batch'],'fraction':entry['fraction']};save()
    scans=[];charges=[];offsets=[0];masses=[];intensities=[]
    try:
        for _,el in ET.iterparse(entry['mzml'],events=['end']):
            if el.tag.split('}')[-1]!='spectrum':continue
            direct={c.get('accession'):c.get('value') for c in el if c.tag.split('}')[-1]=='cvParam'}
            if direct.get('MS:1000511')!='2':el.clear();continue
            if 'MS:1000127' not in direct:raise ValueError('Expected centroid spectrum')
            scan=int(el.get('id').split('scan=')[-1]);arrays={}
            cv={c.get('accession'):c.get('value') for c in el.iter() if c.tag.split('}')[-1]=='cvParam'}
            for arr in el.iter():
                if arr.tag.split('}')[-1]!='binaryDataArray':continue
                params={c.get('accession') for c in arr if c.tag.split('}')[-1]=='cvParam'}
                kind='mz' if 'MS:1000514' in params else 'intensity' if 'MS:1000515' in params else None
                if kind is None:continue
                binary=next(c for c in arr if c.tag.split('}')[-1]=='binary')
                raw=base64.b64decode(binary.text or '',validate=True)
                if 'MS:1000574' in params:raw=zlib.decompress(raw)
                elif 'MS:1000576' not in params:raise ValueError('Unsupported compression')
                dtype='<f8' if 'MS:1000523' in params else '<f4' if 'MS:1000521' in params else None
                if dtype is None:raise ValueError('Unsupported numeric encoding')
                arrays[kind]=np.frombuffer(raw,dtype=dtype)
            mz=arrays['mz'];intensity=arrays['intensity']
            if len(mz)!=len(intensity) or len(mz)!=int(el.get('defaultArrayLength')):raise ValueError('Array length mismatch')
            if not np.isfinite(mz).all() or not np.isfinite(intensity).all() or (intensity<0).any():raise ValueError('Invalid centroid values')
            keep=(mz>=120)&(mz<=136)
            scans.append(scan);charges.append(int(cv.get('MS:1000041','0')))
            masses.append(mz[keep].astype('float64'));intensities.append(intensity[keep].astype('float64'))
            offsets.append(offsets[-1]+int(keep.sum()))
            el.clear()
        if len(scans)!=entry['ms2'] or len(set(scans))!=len(scans):raise ValueError('MS2 scan count mismatch or duplicate scans')
        dest=out/(Path(name).stem+'.npz')
        np.savez_compressed(dest,scan=np.array(scans,dtype='int32'),charge=np.array(charges,dtype='int8'),
            offsets=np.array(offsets,dtype='int64'),mz=np.concatenate(masses),intensity=np.concatenate(intensities))
        # Read back the saved cache and verify boundaries, avoiding silent incomplete writes.
        with np.load(dest) as check:
            assert len(check['scan'])==len(scans) and check['offsets'][-1]==len(check['mz'])==len(check['intensity'])
        state[name].update(status='complete',path=str(dest),ms2=len(scans),window_centroids=offsets[-1],
            empty_window_scans=int(np.sum(np.diff(offsets)==0)),bytes=dest.stat().st_size)
        print('EXTRACTED',name,len(scans),offsets[-1],flush=True)
    except Exception as exc:
        state[name].update(status='failed',error=repr(exc));print('FAILED',name,repr(exc),flush=True)
    save()
print('Reporter-window extraction pass complete; identification and protein quantification remain.',flush=True)
