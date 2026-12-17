"""Build and verify the fixed-payload parallel-sign distribution."""
from hashlib import sha256
import os
from pathlib import Path
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
FILES = """
parallel_seam.py parallel_seam.json PARALLEL_SEAM.md
parallel_shape.py parallel_shape.json PARALLEL_SHAPE.md
parallel_weights.py parallel_weights.json PARALLEL_WEIGHTS.md
parallel_example.py parallel_bound.py parallel_connector.py parallel_case.json
parallel_word.py parallel_reference.py test_parallel_word.py
parallel_limit.py parallel_limit.json PARALLEL_LIMIT.md
parallel_seed.py parallel_seed.json parallel_merged.json PARALLEL_SEED.md
CORE.md core_floor.py queue_cost.py block_floor.py joint_floor.py orbit.py cuts.py
BLOCK_FLOOR.md JOINT_FLOOR.md QUEUE_FLOOR.md out/replay-core.txt
parallel_eleven.py parallel_eleven.json parallel_extended.json PARALLEL_ELEVEN.md
parallel_low.py parallel_low.json parallel_counts.py parallel_counts.json
parallel_ten.py parallel_ten.json parallel_reverse.py parallel_reverse.js
parallel_nine.py parallel_nine.json parallel_full.py js_floor.js joint_floor.js
PARALLEL_WORD.md PARALLEL_TEN.md PARALLEL_COUNTS.md PROJECTION.md PRIOR.md TEXT_BOUNDS.md
emit.py optimize.py paired.py prefixed.py projection.py mappings.py
length_bound.py free_floor.py source_eci.py guess.py reader_prior.py ReaderCheck.java
package.json package-lock.json requirements.txt read.js TEXT_QR.md
""".split()


def pack(target):
    files = [ROOT/name for name in FILES]
    for subdir in ('parallel-word','parallel-nine','parallel-ten','parallel-low','parallel-eleven','parallel-limit','parallel-seed','parallel-seam','core','parallel-full'):
        files.extend(p for p in (ROOT/'out'/subdir).rglob('*') if p.is_file())
    files.extend(ROOT/f'out/replay-reader-{tag}.txt' for tag in ('nine','ten','low','eleven','limit','seed','seam'))
    files.extend((ROOT/'out').glob('replay-*parallel*.txt'))
    with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        z.write(ROOT/'PARALLEL_SEAM.md','README.md')
        for p in files:
            z.write(p,p.relative_to(ROOT))


def build(target):
    pack(target)
    with TemporaryDirectory() as tmp, ZipFile(target) as z:
        assert z.testzip() is None
        z.extractall(tmp)
        folder = Path(tmp)
        env = dict(os.environ,PYTHONPATH=str(ROOT/'.deps'),NODE_PATH=str(ROOT/'node_modules'))
        def run(*args):
            return check_output([sys.executable,'-B',*args],cwd=tmp,env=env,text=True)
        source = ROOT/'.tmp/zxing.tar.gz'
        if source.exists():
            (folder/'.tmp').mkdir()
            (folder/'.tmp/zxing.tar.gz').write_bytes(source.read_bytes())
        run('-m','unittest','test_parallel_word')
        for name,label in [('parallel_example.py','word'),('parallel_connector.py','connector')]:
            log = run(name)
            assert log==(ROOT/f'out/replay-parallel-{label}.txt').read_text()
        checks = [('full',('--base','--images','out/parallel-full'))]
        checks.extend((name,()) for name in ('nine','ten','reverse','low','eleven','limit','seed','seam','shape','weights','counts'))
        for label,args in checks:
            log = run(f'parallel_{label}.py',*args)
            assert log==(ROOT/f'out/replay-parallel-{label}.txt').read_text()
        log = run('parallel_counts.py','--extended')
        assert log==(ROOT/'out/replay-parallel-extended.txt').read_text()
        log = run('parallel_counts.py','--merged')
        assert log==(ROOT/'out/replay-parallel-merged.txt').read_text()
        run('parallel_word.py','out/parallel-seed/lift-input.txt','lift.png','--level','L')
        assert (folder/'lift.png').read_bytes()==z.read('out/parallel-seed/lift-new.png')
        log = run('core_floor.py')
        assert log==(ROOT/'out/replay-core.txt').read_text()
        run('parallel_word.py','out/parallel-limit/short-input.txt','short.png','--level','L')
        assert (folder/'short.png').read_bytes()==z.read('out/parallel-limit/short-new.png')
        run('parallel_word.py','out/parallel-eleven/light-input.txt','smallest.png','--level','L')
        assert (folder/'smallest.png').read_bytes()==z.read('out/parallel-eleven/light-new.png')
        run('parallel_word.py','out/parallel-ten/fill-input.txt','best.png','--level','L')
        assert (folder/'best.png').read_bytes()==z.read('out/parallel-ten/fill-new.png')
        run('parallel_word.py','out/parallel-low/triple-input.txt','small.png','--level','L')
        assert (folder/'small.png').read_bytes()==z.read('out/parallel-low/triple-new.png')
        for name in z.namelist():
            if name.startswith(('out/parallel-','out/core/')):
                assert (folder/name).read_bytes()==z.read(name)
        run('parallel_word.py','out/parallel-word/input.txt','result.png','--level','L')
        assert (folder/'result.png').read_bytes()==z.read('out/parallel-word/new.png')
        assert '[22512, 15258]' in run('parallel_bound.py','out/parallel-word/input.txt')
    print('Extracted distribution passed fixed-input examples, image replay, CLI and price bounds')
    print(target.name,target.stat().st_size,sha256(target.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build(Path(sys.argv[1]))
