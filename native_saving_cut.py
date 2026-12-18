"""Unrestricted lead test for QR wide aligned and middle competing prices."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

import native_carry
from native_bias import check_joins
from native_carry import prepare,table
from native_cover import thresholds
from native_flag import SPLIT,check


def verify(target,left):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    data=prepare(list(table()))
    check(data,SPLIT)
    check_joins(data,False)
    right,flags=thresholds(target,left,False)
    assert min(left,right)>256
    flags.extend(['-DFLAG_PRICE','-DGAIN_COVER','-DINDEX_CUT','-DCUT_PROGRESS'])
    source=Path(native_carry.__file__).resolve().with_suffix('.cpp')
    with TemporaryDirectory() as folder:
        exe=Path(folder)/'cut'
        run(['g++','-std=c++17','-O3',*flags,source,'-o',exe],check=True)
        result=check_output([exe,str(left),str(right),SPLIT,'joins'],input=data,text=True)
    assert result.startswith('Mark any lead above three\n')
    assert 'Cheaper joins covered ' in result
    print(result,end='')
    print('All shifts with D below',target,'stay at lead three or less')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('target',type=int)
    parser.add_argument('left',type=int)
    verify(**vars(parser.parse_args()))
