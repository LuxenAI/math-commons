"""Build a standalone text encoder and test the extracted distribution."""
from hashlib import sha256
import os
from pathlib import Path
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

FILES = """
QUICK.md requirements.txt package-lock.json package.json read.js
text_qr.py text_classes.py text_bounds.py text_proof.py free_floor.py guess_floor.py
emit.py guess.py guess_state.py mappings.py optimize.py
test_text_qr.py utf8_floor.py check_guess_state.py
""".split()

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT/'out/text-proof'


def build(dst):
    dst = dst.resolve()
    with ZipFile(dst,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name in FILES:
            z.write(ROOT/name,'README.md' if name=='QUICK.md' else name)
        for name in ['url','station','hello','address','museum','record']:
            for extension in ['json','png']:
                item = EXAMPLES/(name+'.'+extension)
                z.write(item,'examples/'+item.name)
        for name in ('thai.png','thai.json','thai-utf8.png'):
            z.write(ROOT/'out/record-counts'/name,'examples/'+name)
        for name in ('L.png','L.json','L-control.png'):
            z.write(ROOT/'out/shift-repair'/name,'examples/repair-'+name)
        for label in ('station','url','hello','address','museum'):
            name = label+'-utf8.png'
            z.write(ROOT/'out/text-qr'/name,'examples/'+name)
        z.write(ROOT/'out/declared-text/H-max-utf8.png','examples/record-utf8.png')
    with TemporaryDirectory() as folder, ZipFile(dst) as z:
        assert z.testzip() is None
        z.extractall(folder)
        env = dict(os.environ,PYTHONPATH=str(ROOT/'.deps'),NODE_PATH=str(ROOT/'node_modules'))
        def check(*args):
            return check_output([sys.executable,'-B',*args],cwd=folder,env=env,text=True)
        check('-m','unittest','test_text_qr')
        for item in sorted(Path(folder,'examples').glob('*.json')):
            output = check('text_proof.py',str(item),str(item.with_suffix('.png')))
            assert 'Minimum version proved True' in output
            assert 'Minimum bits proved in this band True' in output
            print(item.name,'PNG, readers, version and price passed',flush=True)
        check('text_qr.py','https://example.com/café/東京駅','url.png','--level','L',
              '--declared','--proof','url.json')
        for suffix in ('.png','.json'):
            assert Path(folder,'url'+suffix).read_bytes()==(EXAMPLES/('url'+suffix)).read_bytes()
    print(dst.name,dst.stat().st_size,sha256(dst.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build(Path(sys.argv[1]))
