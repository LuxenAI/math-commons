"""Run the unrestricted history searches with label tables on disk.

The two modes repeat native_gain.py and native_saving_cover.py with
native_disk.cpp in place of the in-memory search. A run reports the
largest strict cutoff it certifies, which can be below the target.
"""
from argparse import ArgumentParser
from pathlib import Path
from shutil import rmtree
from subprocess import PIPE,Popen,run
from tempfile import TemporaryDirectory,mkdtemp
import os

from native_bias import check_joins
from native_carry import prepare,table
from native_cover import thresholds
from native_flag import SPLIT,check

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT/'native_disk.cpp'
SCALE = 4440


def search(data,flags,args,work,bits,threads):
    """Compile and run one search. Returns its report as a dict of lines."""
    made = work is None
    folder = Path(mkdtemp(prefix='qr-disk-') if made else work)
    folder.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ,QR_DISK_DIR=str(folder),QR_DISK_BITS=str(bits),QR_DISK_THREADS=str(threads))
    try:
        with TemporaryDirectory() as tmp:
            exe = Path(tmp)/'disk'
            run(['g++','-O3','-std=c++17','-DFLAG_PRICE','-DCOVER','-DINDEX_CUT',*flags,SOURCE,'-o',exe],check=True)
            with Popen([exe,*map(str,args)],stdin=PIPE,stdout=PIPE,text=True,env=env) as job:
                result,_ = job.communicate(data)
                assert job.returncode==0
    finally:
        if made:
            rmtree(folder)
    print(result,end='')
    return result


def certified(result,scale,target):
    """Largest strict cutoff in score units, from the last report line."""
    lines = result.splitlines()
    assert lines[-1].startswith('Certified strict cutoff ')
    assert lines[-2].startswith('Long matches ') and lines[-3].startswith('Marked joins below threshold ')
    units = int(lines[-1].split()[-1])
    assert 0<units<=scale*target
    # A score of at most scale*(c-1) is below every marked join when
    # c is the ceiling of the least marked score over the scale.
    return min(target,-(-units//scale))


def gain(target,left,work=None,bits=8,threads=8,log=None):
    """All shifts with B = 25n + Y - X below the result stay at lead three."""
    from native_gain import BIAS,convert,witness
    witness()
    data = convert(prepare(list(table())))
    right = target-left
    assert min(left,right)>256
    check(data,BIAS)
    head = f'Strict B target {target} left {left} right {right}\n'
    print(head,end='',flush=True)
    flags = ['-DGAIN_COVER',f'-DPRICE_SCALE={SCALE}']
    result = search(data,flags,[left,right,BIAS,'joins'],work,bits,threads)
    assert result.startswith('Mark any lead above three\n')
    cutoff = certified(result,SCALE,target)
    print('All shifts with B below',cutoff,'stay at lead three or less')
    if log:
        Path(log).write_text(head+result,encoding='ascii')
    return cutoff


def cover(target,left,states,work=None,bits=8,threads=8,log=None):
    """All shifts with 5 Ymid - 2 Xwide below the result stay inside the states."""
    data = prepare(list(table()))
    check(data,SPLIT)
    check_joins(data,False)
    right,flags = thresholds(target,left,False)
    result = search(data,flags,[left,right,SPLIT,'joins',states],work,bits,threads)
    assert result.startswith('Candidate residuals ')
    units = int(result.splitlines()[-1].split()[-1])
    cutoff = min(target,-(-units//(SCALE//5)))
    print('All shifts with 5 Y - 2 X below',cutoff,'stay inside the candidate residuals')
    if log:
        head = f'Strict cutoff {target} scaled thresholds {SCALE*left} {SCALE//5*target-SCALE*left}\n'
        Path(log).write_text(head+result,encoding='ascii')
    return cutoff


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('gain','cover'))
    parser.add_argument('target',type=int)
    parser.add_argument('left',type=int)
    parser.add_argument('--states',type=Path,default=ROOT/'native_max_saving_states.txt')
    parser.add_argument('--work',type=Path,help='Folder for the tables. Default is a fresh temporary folder')
    parser.add_argument('--bits',type=int,default=8,help='Base two logarithm of the partition count')
    parser.add_argument('--threads',type=int,default=8)
    parser.add_argument('--log',type=Path)
    a = parser.parse_args()
    common = dict(work=a.work,bits=a.bits,threads=a.threads,log=a.log)
    if a.mode=='gain':
        gain(a.target,a.left,**common)
    else:
        cover(a.target,a.left,a.states,**common)
