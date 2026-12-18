"""Additional reader controls for every strict QR price witness."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from native_readers import readers
from native_strict_atlas import ARCHIVE
from reader_prior import packages


def verify(five=False,length=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    packages(False)
    archive = ARCHIVE.with_name('native-strict-five.zip') if five else ARCHIVE
    size = 24 if five else 320
    if length:
        archive = ARCHIVE.with_name('native-strict-length.zip')
        size = 194
    with TemporaryDirectory() as tmp, ZipFile(archive) as z:
        folder = Path(tmp)
        samples = []
        for name in sorted(z.namelist()):
            if name.endswith('.png'):
                stem = name.rsplit('-',1)[0]
                text,h = z.read(stem+'.txt').decode('utf8').splitlines()
                assert '·' not in text
                image = folder/name
                image.write_bytes(z.read(name))
                samples.append((stem[0],image,text,bytes.fromhex(h)))
        assert len(samples)==size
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
            assert raw==(size if name.endswith('.whl') else 0)
            assert count==size
            builds += 1
        assert builds==6


if __name__=='__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--length',action='store_true',help='Check all shortest strict inputs')
    group.add_argument('--five',action='store_true',help='Check the twelve strict lead-four pairs')
    verify(**vars(parser.parse_args()))
