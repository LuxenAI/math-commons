"""Exclude native declared shifts reaching at least five, with no lead cap."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_minimum import allrules, trim


def verify():
    rules = trim(allrules())
    data = ''.join(f'{p} {c} {r} {t}\n' for p,c,r,t in rules)
    src = Path(__file__).with_suffix('.cpp')
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'five'
        run(['g++','-std=c++17','-O3',src,'-o',exe],check=True)
        result = check_output([exe],text=True,input=data)
        assert result.endswith(' matches 0\n')
        print(result,end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
