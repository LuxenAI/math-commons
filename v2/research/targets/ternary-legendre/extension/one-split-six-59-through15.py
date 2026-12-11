"""Verify the normalized half-size restriction using the migration and six new cuts."""
import gzip
import hashlib
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
record = json.loads(gzip.decompress((here / 'one-split-six-59-through15.json.gz').read_bytes()))
archive = (here / 'search-checkpoint.json.gz').read_bytes()
if not (record['base_sha256'] == hashlib.sha256(archive).hexdigest() ==
        '240cda39c4b27103263b3d6d2eb98d6865ceee478413640e4b27433aed4d3dec'):
    raise ValueError('migration digest mismatch')
base = json.loads(gzip.decompress(archive))
batch = runpy.run_path(str(here / 'fixed-row-batch.py'))
groups = ('59-1-0', '59-2-0')
expected = {f'single-batch59/{g}/15-{i}-of-3.out' for g in groups for i in range(3)}
if set(record['raw']) != expected or expected.intersection(base['files']):
    raise ValueError('expected exactly three new cuts per group')
catalog = json.loads(base['files']['single-batch59/manifest.json'])
arithmetic = runpy.run_path(str(here / 'one-split-six.py'))
normalize = arithmetic['proj']['normalize']
residuals = {normalize(59, i, j) for i, j, kind, _ in arithmetic['load_records'](59)
             if kind in ('open', 'partial')}
covered = set()
with TemporaryDirectory() as tmp:
    for group in groups:
        info = catalog[group]
        if info['source_sha256'] != hashlib.sha256((here / 'fixed-row-batch.cpp').read_bytes()).hexdigest():
            raise ValueError('producer mismatch')
        if info['packet_sha256'] != hashlib.sha256(batch['data'](info['rows']).encode('ascii')).hexdigest():
            raise ValueError('packet mismatch')
        mapped = {word: batch['fold'](word)
                  for entries in info['originals'].values() for word, dilation in entries}
        if sorted({row for variance, row, _ in mapped.values()}) != info['rows'] or any(
                variance != info['variance'] for variance, row, _ in mapped.values()):
            raise ValueError('incorrect mapping of first rows into the packet')
        covered.update(mapped)
        paths = []
        for cut in range(16):
            for part in range(3):
                name = f'single-batch59/{group}/{cut}-{part}-of-3.out'
                raw = (record['raw'] if cut == 15 else base['files'])[name]
                if raw.splitlines()[-1].split()[:4] != ['cut', str(cut), str(part), '3']:
                    raise ValueError(f'incorrect cut {name}')
                path = Path(tmp) / f'{group}-{cut}-{part}.out'
                path.write_text(raw, encoding='ascii')
                paths.append(path)
        result = batch['audit_files'](info, paths, 3, complete=False)
        first = sum(r['first_prime_masks'] for r in result['rows'])
        second = sum(r['second_prime_masks'] for r in result['rows'])
        mates = sum(len(r['mates']) for r in result['rows'])
        if result['cuts'] != 48 or second or mates:
            raise ValueError('half-size exclusion failed')
        print(f'{group}: {result["cuts"]} cuts, first={first}, second={second}, mates={mates}')
if len(residuals) != 38 or not residuals <= covered:
    raise ValueError('arithmetic residuals missing from physical groups')
print(f'All {len(residuals)} arithmetic residuals covered by {len(covered)} tested first rows')
