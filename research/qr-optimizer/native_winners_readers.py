"""Check the wide winners or the complete collection on six more reader builds."""
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile

from native_readers import readers
from native_winners import FILES
from reader_prior import packages


def verify(ties=False,length=False,frontier=False,deeper=False,equality=False,levels=False,period=False,saving=False,grid=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    packages(False)
    archive = FILES.with_name('native-ties.zip') if ties else FILES
    expected = 466 if ties else 16
    if grid:
        assert not (saving or period or levels or equality or deeper or frontier or length or ties)
        archive,expected = FILES.with_name('native-grid-saving.zip'),204
    if saving:
        assert not (period or levels or equality or deeper or frontier or length or ties)
        archive,expected = FILES.with_name('native-max-saving.zip'),210
    if period:
        assert not (levels or equality or deeper or frontier or length or ties)
        archive,expected = FILES.with_name('native-saving-period.zip'),96
    if levels:
        assert not (equality or deeper or frontier or length or ties)
        archive,expected = FILES.with_name('native-strict-levels.zip'),20
    if equality:
        assert not (deeper or frontier or length or ties)
        archive,expected = FILES.with_name('native-strict-sum.zip'),58
    if deeper:
        assert not (frontier or length or ties)
        archive,expected = FILES.with_name('native-strict-deeper.zip'),10
    if frontier:
        assert not (length or ties)
        archive,expected = FILES.with_name('native-frontier.zip'),1318
    if length:
        assert not ties
        archive,expected = FILES.with_name('native-open-length.zip'),204
    with TemporaryDirectory() as tmp, ZipFile(archive) as z:
        folder = Path(tmp)
        images = []
        for name in sorted(z.namelist()):
            if name.endswith('.png'):
                dest = folder/name
                dest.write_bytes(z.read(name))
                text,h = z.read(name.rsplit('-',1)[0]+'.txt').decode('utf8').splitlines()
                assert (frontier or length or deeper or equality or levels or period or saving or grid or '·' in text) and '・' not in text
                images.append((name[0],dest,text,bytes.fromhex(h)))
        assert len(images)==expected
        dots = sum(t.count('·') for _,_,t,_ in images)
        if deeper or equality or levels:
            assert dots==0
        else:
            assert frontier or length or ties or period or saving or grid or dots==1762
        seen = set()
        for name,results in readers(folder,images):
            changes = byte_checks = 0
            for (e,path,text,raw),(s,h,level) in zip(images,results,strict=True):
                target = text.replace('·','・') if name.startswith('java-') else text
                assert level==e and s==target,(name,path.name)
                changes += sum(a!=b for a,b in zip(text,s,strict=True))
                if h is not None:
                    assert bytes.fromhex(h)==raw
                    byte_checks += 1
            assert changes==(dots if name.startswith('java-') else 0)
            assert byte_checks==(expected if name.endswith('.whl') else 0)
            print(name,'images',len(images),'middle-dot replacements',changes,'raw checks',byte_checks)
            seen.add(name)
        assert len(seen)==6


if __name__=='__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--grid',action='store_true',help='Check maximum savings at minimum grids')
    group.add_argument('--saving',action='store_true',help='Check maximum bit savings by start')
    group.add_argument('--period',action='store_true',help='Check all twelve savings classes at four levels')
    group.add_argument('--levels',action='store_true',help='Check the ten strict reductions')
    group.add_argument('--equality',action='store_true',help='Check every strict equality pair')
    group.add_argument('--deeper',action='store_true',help='Check the five strict price pairs')
    group.add_argument('--frontier',action='store_true',help='Check all nondominated plans')
    group.add_argument('--length',action='store_true',help='Check all 102 shortest pairs')
    group.add_argument('--ties',action='store_true',help='Replay all 102 reduced starts')
    verify(**vars(parser.parse_args()))
