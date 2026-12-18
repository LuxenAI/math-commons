"""Produce and independently replay the two encodings for every version and level."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from emit import render, stream
from native_atlas import ARCHIVE, load
import native_cut
import native_middle
from native_peak import route_peak
from optimize import Plan


def generate(dst):
    with redirect_stdout(StringIO()):
        prices = {(v,e,False):(u,x,y) for (e,v),(n,x,u,y,_) in load().items()}
    for module in native_middle,native_cut:
        original,controls = module.OUT,module.RENDER
        module.OUT = dst/original.name
        module.RENDER = {k:v for k,v in prices.items() if (k[0]<=27)==(module is native_middle)}
        try:
            with redirect_stdout(StringIO()):
                module.check()
            for file in original.iterdir():
                assert file.read_bytes()==(module.OUT/file.name).read_bytes()
            assert len(list(module.OUT.glob('*.png')))==2*len(module.RENDER)
        finally:
            module.OUT,module.RENDER = original,controls


def pack(dst):
    with ZipFile(ARCHIVE,'w') as z:
        for root in sorted(dst.iterdir()):
            for file in sorted(root.iterdir()):
                if file.name=='prices.csv':
                    continue
                info = ZipInfo(file.name)
                info.compress_type = ZIP_DEFLATED
                z.writestr(info,file.read_bytes())


def check(z,*,decode=True):
    names = set()
    unique = set()
    shifted = dots = 0
    for (e,v),(n,x,u,y,_) in load().items():
        key = f'{e}-{v}'
        names.add(key+'.txt')
        text,h = z.read(key+'.txt').decode('utf8').splitlines()
        raw = bytes.fromhex(h)
        assert len(text)==n and len(raw)==2*n
        dots += '·' in text
        assert v==u or '·' in text
        for label,version,bits in [('aligned',v,x),('best',u,y)]:
            seg = f'{key}-{label}.segments'
            png = f'{key}-{label}.png'
            names.update((seg,png))
            items = [line.split() for line in z.read(seg).decode('ascii').splitlines()]
            parts = tuple((int(a),int(m),bytes.fromhex(w)) for a,m,w in items)
            assert all(a for a,m,w in parts)
            assert b''.join(w for a,m,w in parts)==raw
            assert len(stream(version,parts))==bits
            plan = Plan(bits,parts)
            peak = route_peak(text,raw,plan)
            assert peak==(3 if u<v and label=='best' else 0)
            shifted += peak>0
            image = z.read(png)
            if decode:
                assert image==render(text,raw,e,version,parts),png
            unique.add(image)
        assert (z.read(key+'-aligned.png')==z.read(key+'-best.png'))==(v==u)
    assert len(z.namelist())==len(names)==800 and set(z.namelist())==names
    assert len(unique)==262 and shifted==102
    print('160 inputs, 320 segment lists, 320 PNGs,',len(unique),'distinct symbols')
    print('Improved',shifted,'unchanged',160-shifted,'inputs with middle dots',dots)


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--replay',action='store_true',help='Decode and regenerate from saved segments')
    args = parser.parse_args()
    if not args.replay:
        with TemporaryDirectory() as tmp:
            generate(Path(tmp))
            pack(Path(tmp))
    with ZipFile(ARCHIVE) as z:
        check(z,decode=args.replay)


if __name__=='__main__':
    main()
