"""Download and verify all files listed in the saved PXD031663 manifest."""

from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import threading
import time

ROOT = Path(__file__).resolve().parent
DESTINATION = ROOT / 'LCMS_蛋白组数据' / '03_胰腺癌类器官_PXD031663'
FILES = json.loads((DESTINATION / 'PRIDE_files.json').read_text(encoding='utf-8'))
STATE_PATH = DESTINATION / 'full_download_status.json'
STATE_LOCK = threading.Lock()
STATES = {}
START = time.monotonic()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(4 * 1024 * 1024), b''):
            result.update(chunk)
    return result.hexdigest()


def set_state(name, **values):
    with STATE_LOCK:
        STATES[name].update(values)


def download(item):
    name = item['fileName']
    path = DESTINATION / name
    partial = DESTINATION / (name + '.part')
    expected = item['fileSizeBytes']
    if path.exists():
        if path.stat().st_size != expected:
            raise ValueError(f'Existing completed file has unexpected size: {name}')
        set_state(name, status='verified', sha256=digest(path))
        return
    ftp = next(location['value'] for location in item['publicFileLocations']
               if location['value'].startswith('ftp://ftp.pride.ebi.ac.uk/'))
    url = ftp.replace('ftp://', 'https://', 1)
    set_state(name, status='downloading')
    error_path = DESTINATION / (name + '.download.log')
    for attempt in range(1, 5):
        set_state(name, attempt=attempt)
        if not partial.exists() or partial.stat().st_size != expected:
            with error_path.open('ab') as error_handle:
                result = subprocess.run([
                    'curl.exe', '--fail', '--location', '--silent', '--show-error',
                    '--retry', '4', '--retry-all-errors', '--retry-delay', '3',
                    '--connect-timeout', '30', '--max-time', '1800',
                    '--speed-limit', '1024', '--speed-time', '90',
                    '--continue-at', '-', '--output', str(partial), url,
                ], stdout=subprocess.DEVNULL, stderr=error_handle)
            if result.returncode != 0:
                set_state(name, last_curl_exit=result.returncode)
        if partial.exists() and partial.stat().st_size == expected:
            checksum = digest(partial)
            partial.replace(path)
            set_state(name, status='verified', sha256=checksum, verified_at=utc_now())
            return
        time.sleep(3)
    set_state(name, status='failed', error='Download did not reach the expected byte count')
    raise RuntimeError(f'Incomplete download: {name}')


def write_status():
    with STATE_LOCK:
        entries = [dict(value) for value in STATES.values()]
    saved = 0
    for entry in entries:
        path = DESTINATION / entry['file_name']
        partial = DESTINATION / (entry['file_name'] + '.part')
        if path.exists():
            saved += path.stat().st_size
        elif partial.exists():
            saved += partial.stat().st_size
    total = sum(item['fileSizeBytes'] for item in FILES)
    completed = sum(entry['status'] == 'verified' for entry in entries)
    status = {
        'project': 'PXD031663', 'updated_at': utc_now(),
        'total_files': len(entries), 'verified_files': completed,
        'total_bytes': total, 'downloaded_bytes': saved,
        'percentage': round(saved * 100 / total, 2),
        'elapsed_seconds': round(time.monotonic() - START),
        'failed_files': [entry['file_name'] for entry in entries if entry['status'] == 'failed'],
        'files': entries,
    }
    temporary = STATE_PATH.with_suffix('.tmp')
    temporary.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(STATE_PATH)
    print(f'PROGRESS {completed}/{len(entries)} verified; {saved / 1e9:.3f}/{total / 1e9:.3f} GB; {status["percentage"]}%', flush=True)
    return status


if __name__ == '__main__':
    assert len(FILES) == 193
    assert len({item['fileName'] for item in FILES}) == 193
    needed = 0
    for item in FILES:
        name = item['fileName']
        assert Path(name).name == name and '/' not in name and '\\' not in name
        STATES[name] = {'file_name': name, 'expected_bytes': item['fileSizeBytes'], 'status': 'pending'}
        path = DESTINATION / name
        partial = DESTINATION / (name + '.part')
        present = path.stat().st_size if path.exists() else (partial.stat().st_size if partial.exists() else 0)
        needed += max(0, item['fileSizeBytes'] - present)
    if shutil.disk_usage(DESTINATION).free < needed + 2 * 1024**3:
        raise RuntimeError('Insufficient free space for project plus a 2 GiB reserve')
    write_status()
    errors = []
    with ThreadPoolExecutor(max_workers=4) as executor:
        pending = {executor.submit(download, item): item['fileName'] for item in FILES}
        while pending:
            completed, _ = wait(pending, timeout=20)
            for future in completed:
                name = pending.pop(future)
                try:
                    future.result()
                except Exception as exc:
                    errors.append(name)
                    set_state(name, status='failed', error=str(exc))
                    print('FAILED', name, str(exc), flush=True)
            write_status()
    final = write_status()
    if errors:
        raise SystemExit(f'{len(errors)} files failed; rerun this script to resume')
    with (DESTINATION / 'full_project_sha256.tsv').open('w', encoding='utf-8-sig') as handle:
        handle.write('file_name\tbytes\tsha256\n')
        for entry in final['files']:
            handle.write(f'{entry["file_name"]}\t{entry["expected_bytes"]}\t{entry["sha256"]}\n')
    print('COMPLETE All 193 project files downloaded, byte counts verified and SHA-256 recorded.', flush=True)
