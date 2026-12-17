"""Make a self-contained replay kit for the ordered core bounds."""
from hashlib import sha256
import os
from pathlib import Path
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
FILES = """
CORE_RATES.md core_rates.py CORE_LENGTHS.md core_lengths.py PRIOR.md CORE_ORDER.md CORE_BYTES.md CORE.md BLOCK_FLOOR.md QUEUE_FLOOR.md JOINT_FLOOR.md
core_gap.txt core_gap.py core_order.py core_bytes.py core_floor.py
queue_cost.py block_floor.py joint_floor.py joint_floor.js orbit.py cuts.py
emit.py optimize.py paired.py prefixed.py projection.py mappings.py
length_bound.py free_floor.py source_eci.py guess.py js_floor.js
package.json package-lock.json requirements.txt read.js PROJECTION.md
""".split()


def build(target):
    files = [ROOT/name for name in FILES]
    for folder in ('core','core-gap','core-rates','core-lengths'):
        files.extend(sorted((ROOT/'out'/folder).glob('*')))
    for name in ('core','core-order','core-bytes','core-gap','core-rates','core-lengths'):
        files.append(ROOT/f'out/replay-{name}.txt')
    with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        z.write(ROOT/'CORE_RATES.md','README.md')
        for p in files:
            z.write(p,p.relative_to(ROOT))
    with TemporaryDirectory() as tmp, ZipFile(target) as z:
        assert z.testzip() is None
        z.extractall(tmp)
        work = Path(tmp)
        env = dict(os.environ,PYTHONPATH=str(ROOT/'.deps'),NODE_PATH=str(ROOT/'node_modules'))
        source = ROOT/'.tmp/zxing.tar.gz'
        if source.exists():
            (work/'.tmp').mkdir()
            (work/'.tmp/zxing.tar.gz').write_bytes(source.read_bytes())
        for script,label in [('order','core-order'),('gap','core-gap'),('rates','core-rates'),('lengths','core-lengths'),
                             ('bytes','core-bytes'),('floor','core')]:
            log = check_output([sys.executable,'-B',f'core_{script}.py'],cwd=tmp,env=env)
            assert log==z.read(f'out/replay-{label}.txt')
            print('Replayed',label,flush=True)
        for name in z.namelist():
            if name.startswith('out/core'):
                assert (work/name).read_bytes()==z.read(name)
        print('Matched every output and all PNG files')
    print(target.name,target.stat().st_size,sha256(target.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build(Path(sys.argv[1]))
