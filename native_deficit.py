"""Unrestricted aligned price deficits on native shifts, with the middle dot."""
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_carry import trim
from native_limit import pages,table

SOURCE = Path(__file__).with_name('native_costcuts.cpp')
CUTS = ((1,1,1,0),(94,176,30,4))


def labels():
    # Aligned pages are forced on 20, 29 and 30. Code 31 permits 29 and 30.
    rows = []
    opener = set()
    for p,c,r,t,e,m,w in table():
        choices = pages(m,w)
        flag = 31 if choices==(29,30) else choices[0]
        assert (flag==20)==(m==8)
        if p==0 and c and t&65535==c and t>>16:
            opener.add((c,e,t>>16,flag,r))
        rows.append((p,c,r,t&65535,t>>16,flag))
    assert opener=={(ord('”'),15,177,31,0)}
    result = sorted(set(trim(rows)))
    assert len(result)==128035
    return result


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    data = ''.join(' '.join(map(str,row))+'\n' for row in labels())
    print('Distinct aligned rules',len(data.splitlines()))
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'deficit'
        run(['g++','-std=c++17','-O3','-DNATIVE_DEFICIT',SOURCE,'-o',exe],check=True)
        for left,right,a,b in CUTS:
            log = check_output([exe,*map(str,(left,right,a,b))],input=data,text=True)
            assert log.endswith(f'total {left+right}\n')
            print(log,end='')
            print('Aligned deficit',a,'d +',b,'k at least',left+right,flush=True)


if __name__=='__main__':
    verify()
