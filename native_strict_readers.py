"""Additional reader controls for every strict QR price witness."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from native_readers import readers
from native_strict_atlas import ARCHIVE
from reader_prior import packages


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    packages(False)
    with TemporaryDirectory() as tmp, ZipFile(ARCHIVE) as z:
        folder = Path(tmp)
        samples = []
        for e in 'LMQH':
            for v in range(1,41):
                stem = f'{e}-{v}'
                text,h = z.read(stem+'.txt').decode('utf8').splitlines()
                assert '·' not in text
                for label in ('aligned','best'):
                    image = folder/f'{stem}-{label}.png'
                    image.write_bytes(z.read(image.name))
                    samples.append((e,image,text,bytes.fromhex(h)))
        builds = 0
        for name,results in readers(folder,samples):
            count = raw = 0
            misses = []
            for (e,image,text,data),(s,h,level) in zip(samples,results,strict=True):
                assert e==level,(name,image.name)
                if text==s:
                    count += 1
                else:
                    misses.append(image.name)
                if h is not None:
                    assert bytes.fromhex(h)==data,(name,image.name)
                    raw += 1
            print(name,count,'of',len(samples),'texts, all levels matched, raw checks',raw)
            if misses:
                print('Text differences',*misses)
            assert raw==(320 if name.endswith('.whl') else 0)
            assert count==320
            builds += 1
        assert builds==6


if __name__=='__main__':
    verify()
