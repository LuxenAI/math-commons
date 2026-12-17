"""Check the eight wide winners on six additional reader builds."""
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile

from native_readers import readers
from native_winners import FILES
from reader_prior import packages


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    packages(False)
    with TemporaryDirectory() as tmp, ZipFile(FILES) as z:
        folder = Path(tmp)
        images = []
        for name in sorted(z.namelist()):
            if name.endswith('.png'):
                dest = folder/name
                dest.write_bytes(z.read(name))
                text,h = z.read(name.rsplit('-',1)[0]+'.txt').decode('utf8').splitlines()
                assert '·' in text and '・' not in text
                images.append((name[0],dest,text,bytes.fromhex(h)))
        assert len(images)==16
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
            assert changes==(1762 if name.startswith('java-') else 0)
            assert byte_checks==(16 if name.endswith('.whl') else 0)
            print(name,'images',len(images),'middle-dot replacements',changes,'raw checks',byte_checks)
            seen.add(name)
        assert len(seen)==6


if __name__=='__main__':
    verify()
