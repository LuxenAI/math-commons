"""Native-word reader controls using temporary 40-L symbols and cached packages."""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from subprocess import check_output
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import sys
import tarfile

from PIL import Image

from reader_prior import NODE, PACKAGES, TMP, modules

HERE = Path(__file__).resolve().parent


def batches(folder):
    from core_native_align import native
    from emit import render, stream
    from mappings import HANZI, PLAIN
    from optimize import capacity
    import source_eci
    copyfile(source_eci.TEMP/'zxing.tar.gz',folder/'zxing.tar.gz')
    source_eci.TEMP = folder
    auto,_ = native()
    hanzi = set(PLAIN.items())
    strict = set(HANZI.items())
    extra = hanzi-strict
    kanji = auto-hanzi
    assert strict<hanzi<auto and (len(kanji),len(strict),len(extra))==(6872,7104,13)
    assert all(source_eci.single(20,w)==c for c,w in kanji)
    assert all(source_eci.single(29,w)==c for c,w in strict)
    assert all(source_eci.single(29,w)!=c for c,w in extra)
    families = [('K-auto',kanji,0,8),('K-20',kanji,20,8),
                ('H-auto',strict,0,13),('H-29',strict,29,13),
                ('B-29',strict,29,4),('X-auto',extra,0,13)]
    for name,values,eci,mode in families:
        rows = sorted(values,key=lambda z:z[1])
        print(name,len(rows),'words, ECI',eci,'mode',mode,flush=True)
        for j in range(0,len(rows),1400):
            batch = rows[j:j+1400]
            t = ''.join(c for c,w in batch)
            r = b''.join(w for c,w in batch)
            segments = [(eci,mode,r)]
            assert len(stream(40,segments))<=capacity(40,'L')
            path = folder/f'{name}-{j//1400}.png'
            path.write_bytes(render(t,r,'L',40,segments))
            yield name,path,t,r
    # Check the sole disputed Kanji both ways in isolation.
    c,w = '―',bytes.fromhex('815c')
    assert (c,w) in kanji
    for e in (0,20):
        path = folder/f'K-{e}-815c.png'
        path.write_bytes(render(c,w,'L',40,[(e,8,w)]))
        yield 'K-single',path,c,w
    # Decode the 13 exceptional Hanzi individually as well. A replacement
    # can change length or consume an adjacent byte in another decoder.
    for c,w in sorted(extra,key=lambda z:z[1]):
        path = folder/f'X-{w.hex()}.png'
        path.write_bytes(render(c,w,'L',40,[(0,13,w)]))
        yield 'single',path,c,w


def wheel_reader(wheel,folder):
    with ZipFile(TMP/wheel) as archive:
        for name in archive.namelist():
            if name.startswith('zxingcpp') and name.endswith(('.py','.so')):
                assert '..' not in Path(name).parts
                archive.extract(name,folder)
    sys.path.insert(0,str(folder))
    import zxingcpp as z
    assert Path(z.__file__).resolve().is_relative_to(folder.resolve())
    for line in sys.stdin:
        image = Image.open(line.strip()).convert('L')
        out = z.read_barcode(image,formats=z.BarcodeFormat.QRCode,
                             text_mode=z.TextMode.Plain,is_pure=True)
        assert out and out.valid
        print(json.dumps([out.text,out.bytes.hex(),out.ec_level]))


def grid_reader(cmd,data):
    for row in check_output(cmd,input=data).splitlines():
        fields = row.split()
        if len(fields)!=2:
            raise ValueError(f'Decoder returned {row!r}')
        level,value = fields
        yield b64decode(value).decode(),None,level.decode()


def readers(folder,images):
    data = ''.join(modules(p)+'\n' for family,p,t,r in images).encode()
    for name in ('java-2.3.0.jar','java-3.5.3.jar'):
        cmd = ['java','-Xmx128m','-XX:-UsePerfData','-Djava.io.tmpdir='+str(folder),
               '-cp',TMP/name,'ReaderCheck.java']
        yield name,grid_reader(cmd,data)
    with tarfile.open(TMP/'qrcode-5.1.0.tgz') as archive:
        for item in archive:
            if item.isfile() and item.name.startswith('package/cjs/') and item.name.endswith('.cjs'):
                archive.extract(item,folder,filter='data')
    entry = folder/'package/cjs/index.cjs'
    yield '@nuintun/qrcode 5.1.0',grid_reader(['node','--max-old-space-size=128','-e',NODE,entry],data)
    paths = ''.join(str(p)+'\n' for family,p,t,r in images).encode()
    for wheel in sorted(k for k in PACKAGES if k.endswith('.whl')):
        cmd = [sys.executable,'-B',__file__,wheel,folder/wheel]
        lines = check_output(cmd,input=paths).splitlines()
        yield wheel,(json.loads(line) for line in lines)


def codes(s):
    return ' '.join(f'U+{ord(z):04X}' for z in s)


def java_text(family,t,r):
    # Exact expectations for the tested OpenJDK 21 decoder. A single
    # long GB2312 segment need not concatenate individual replacements.
    if family in ('K-auto','K-20','K-single'):
        return t.replace('―','—')
    if family=='X-auto':
        assert r.hex()=='a1a4a1aa'+''.join(f'a2{x:02x}' for x in range(161,171))+'a2e3'
        return '・―\ufffd、\ufffd\ufffd＂あアΒБá'+'\ufffd'*4
    if family=='single':
        return {'a1a4':'・','a1aa':'―','a2aa':'\ufffd'}.get(r.hex(),'\ufffd'*2)
    return t


def check(folder,images):
    assert len(images)==44
    print(len(images),'temporary images verified at 40-L by both pinned readers',flush=True)
    for name,replies in readers(folder,images):
        count = Counter()
        good = 0
        print(name,flush=True)
        for (family,path,t,r),(s,h,level) in zip(images,replies,strict=True):
            assert level=='L'
            if h is not None:
                assert bytes.fromhex(h)==r
            expected = java_text(family,t,r) if name.startswith('java-') else t
            assert s==expected,(name,path.stem,codes(s)[:200])
            good += (s==t)
            if t==s:
                count[family] += len(t)
            elif family in ('single','X-auto'):
                print(path.stem,codes(t),'returned',codes(s))
            else:
                for i,(x,y) in enumerate(zip(t,s,strict=True)):
                    if x==y:
                        count[family] += 1
                    else:
                        word = r[2*i:2*i+2].hex()
                        assert word=='815c'
                        print(path.stem,word,codes(x),'returned',codes(y))
        expected = {'K-auto':6872,'K-20':6872,'H-auto':7104,'H-29':7104,
                    'B-29':7104,'X-auto':13,'K-single':2,'single':13}
        if name.startswith('java-'):
            expected.update({'K-auto':6871,'K-20':6871,'K-single':0,'X-auto':0,'single':0})
            assert good==26
        else:
            assert good==44
        assert count==Counter(expected)
        print('Exact images',good,'of',len(images),'matching cells by test group',dict(count),
              flush=True)


def verify():
    for name,(_,digest) in PACKAGES.items():
        assert sha256((TMP/name).read_bytes()).hexdigest()==digest
    print('Cached reader hashes verified')
    print('Java',check_output(['java','-XX:-UsePerfData','--version']).decode().splitlines()[0])
    print('Node',check_output(['node','--version']).decode().strip())
    with TemporaryDirectory(dir=HERE) as tmp:
        folder = Path(tmp)
        images = list(batches(folder))
        check(folder,images)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    if len(sys.argv)==1:
        verify()
    else:
        assert sys.argv[1] in PACKAGES and sys.argv[1].endswith('.whl')
        wheel_reader(sys.argv[1],Path(sys.argv[2]))
