"""Check whether reaching five completed characters can attain n+d <= 101."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from native_strict import trim
from native_strict_repeats import ROOT,strict

FILE = Path(__file__).with_suffix('.txt')
SOURCE = Path(__file__).with_suffix('.cpp')


def rules():
    live = trim([(p,c,r,x,y,e,m) for p,c,r,x,y,(_,e,m,_) in strict()])
    rows = sorted({(p,c,r,x,y,m) for p,c,r,x,y,e,m in live})
    assert len(rows)==127595
    lines = FILE.read_text(encoding='ascii').splitlines()
    assert int(lines[0])==100
    weights = {int(k):int(w) for k,w in (line.split() for line in lines[1:])}
    assert len(weights)==len(lines)-1==5361 and 0 not in weights
    def value(k):
        return weights.get(k,0)
    jumps = [value(-r)+value(x)+value(y)-value(-p)-value(c)
             for p,c,r,x,y,m in rows]
    assert max(jumps)==99 and value(177)==-210
    print('Distinct rules',len(rows),'weights',len(weights),'largest potential rise',max(jumps),flush=True)
    return ''.join(' '.join(map(str,row))+'\n' for row in rows)


def verify(progress=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    data = rules()
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'global'
        flags = ['-DSUM_PROGRESS'] if progress else []
        run(['g++','-std=c++17','-O3',*flags,'-I',ROOT,SOURCE,'-o',exe],check=True)
        run([exe,FILE],input=data,text=True,check=True)


if __name__=='__main__':
    verify()
