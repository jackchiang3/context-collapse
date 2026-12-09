"""Verify preserved artifacts and reproduce tables without modifying the repository."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def main():
    manifest = json.loads((ROOT / 'provenance/sha256.json').read_text())
    for name, expected in manifest.items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f'Preserved file changed: {name}')
    print(f'Integrity: {len(manifest)} original files unchanged')
    for version, expected in [(5, 1300), (6, 10800)]:
        with zipfile.ZipFile(ROOT / f'data/context-collapse-v{version}-results.zip') as archive:
            if archive.testzip() is not None:
                raise ValueError('Archive CRC failure')
            rows = [json.loads(line) for line in archive.read('results.jsonl').splitlines()]
        if len(rows) != expected:
            raise ValueError(f'Unexpected V{version} record count')
    with tempfile.TemporaryDirectory(prefix='context-collapse-') as temporary:
        folder = Path(temporary)
        shutil.copy2(ROOT / 'scripts/audit_original.py', folder / 'audit.py')
        shutil.copytree(ROOT / 'data', folder / 'data')
        subprocess.run([sys.executable, '-E', str(folder / 'audit.py')], check=True)
        for name in ['v5_recomputed.csv', 'v6_recomputed.csv', 'paired_recomputed.csv']:
            with (folder / name).open(newline='') as generated, (ROOT / 'results' / name).open(newline='') as original:
                if list(csv.reader(generated)) != list(csv.reader(original)):
                    raise ValueError(f'Recomputed table differs: {name}')
            print(f'Exact CSV cell match: {name}')
    notebook = json.loads((ROOT / 'notebooks/Context_Collapse_V6.ipynb').read_text())
    for index, cell in enumerate(notebook['cells']):
        if cell['cell_type'] == 'code':
            compile(''.join(cell['source']), f'cell-{index}', 'exec')
            if cell.get('outputs') or cell.get('execution_count') is not None:
                raise ValueError('Notebook contains runtime outputs or execution counts')
    print('Notebook code syntax and clean outputs: PASS (inference not executed)')

if __name__ == '__main__':
    main()
