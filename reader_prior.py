"""Decoder controls for saved QR images. Public downloads are a separate step."""
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
from subprocess import check_output, run
import sys
import tarfile
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

from PIL import Image

TMP = Path('.tmp/reader-prior')
JAVA = 'https://repo.maven.apache.org/maven2/com/google/zxing/core/'
PYPI = 'https://files.pythonhosted.org/packages/'
PACKAGES = {
    'java-2.3.0.jar': (JAVA+'2.3.0/core-2.3.0.jar',
        'd02eec73f8a247d4bfbf94b6f922090179140330e252f4bad424fc769217ba12'),
    'java-3.5.3.jar': (JAVA+'3.5.3/core-3.5.3.jar',
        '8d8064c1636fdaef7189dd9055c7d59950a8940a12f2293956446ec3c109fd82'),
    'qrcode-5.1.0.tgz': ('https://registry.npmjs.org/@nuintun/qrcode/-/qrcode-5.1.0.tgz',
        'a2e87ee32f955b1b7e9e832c2bef7ef7acdcc728bfed1181523bdb7496d6d2a0'),
    'cpp-2.2.0.whl': (PYPI+'5a/24/11d8dc758a044cb921f5f34d3136fee5f0896f37b9eab7ee3f9d47f8ad46/'
        'zxing_cpp-2.2.0-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl',
        'c0b35274af536ac9091d446ba0f69840feba62525feddf24b7b8991d924d6543'),
    'cpp-3.0.0.whl': (PYPI+'39/0f/03f09d048b7dde279a5bed8839ffbb21f7e8995747afa17970791c0356ff/'
        'zxing_cpp-3.0.0-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl',
        'cfdf7a393541f4cd7c7c9329ec5d56b49a5cfc91bf24cdc53ec301d41c2afd68'),
    'cpp-3.2.2.whl': (PYPI+'3d/f5/5f6f882237cea275cda607fbb2b7d794a6817f5bb61fa81bdda01de09854/'
        'zxing_cpp-3.2.2-cp312-abi3-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl',
        '740147d018fabcbe586a5ab12c15de705f978d9f125137c4b49666334275facb'),
}


def packages(fetch):
    TMP.mkdir(exist_ok=True,parents=True)
    for name,(url,digest) in PACKAGES.items():
        dest = TMP/name
        if fetch and not dest.exists():
            with urlopen(url,timeout=40) as response:
                data = response.read()
            assert sha256(data).hexdigest()==digest
            dest.write_bytes(data)
        assert sha256(dest.read_bytes()).hexdigest()==digest
        if fetch:
            print('Verified',name,flush=True)


def text_cases():
    for folder,record in (('text-qr',(
        ('url','L'),('hello','Q'),('station','Q'),('address','H'),('museum','M'),
        ('8-L','L'),('9-M','M'),('12-Q','Q'),('14-H','H'),('26-H','H'))),
        ('utf8-floor',[(e+'-short',e) for e in 'LMQH']+
                      [(f'hole-{i}','H') for i in (19,20,21)])):
        for name,level in record:
            path = Path('out')/folder/(name+'.png')
            text,raw = path.with_suffix('.txt').read_text().splitlines()[:2]
            yield path,text,bytes.fromhex(raw),level


def fixed_family():
    from importlib import import_module
    if sys.argv[1:2] in (['nine'],['ten'],['low'],['eleven'],['limit'],['seed'],['seam']):
        return import_module('parallel_'+sys.argv[1])
    return None


def cases():
    if 'implicit' in sys.argv[1:]:
        for path in sorted(Path('out/core-implicit').glob('*.png')) + sorted(Path('out/core-cycle').glob('*.png')) + sorted(Path('out/core-suffix').glob('*.png')):
            name = path.stem.rsplit('-',1)[0]
            t,h = (path.parent/(name+'.txt')).read_text(encoding='utf8').splitlines()
            yield path,t,bytes.fromhex(h),name[0]
        return
    if 'raw' in sys.argv[1:]:
        for folder in ('core-triple-151','core-triple-all','core-triple-caps'):
            for path in sorted((Path('out')/folder).glob('*.png')):
                fields = path.stem.split('-')
                key = '-'.join(fields[:2]) if folder=='core-triple-all' else fields[0]
                data = (path.parent/(key+'.txt')).read_text(encoding='utf8').splitlines()
                if folder=='core-triple-151':
                    words = [line.split() for line in data]
                    t,h = ''.join(row[0] for row in words),''.join(row[3] for row in words)
                else:
                    t,h = data
                yield path,t,bytes.fromhex(h),fields[1]
        return
    if 'curve' in sys.argv[1:]:
        for folder in ('core-triple-curve','core-triple-fill'):
            for path in sorted((Path('out')/folder).glob('*.png')):
                if folder=='core-triple-fill':
                    level = path.stem[0]
                    txt = path.with_name(path.stem.rsplit('-',1)[0]+'.txt')
                else:
                    level = 'H'
                    txt = path.with_suffix('.txt')
                t,h = txt.read_text(encoding='utf8').splitlines()[:2]
                yield path,t,bytes.fromhex(h),level
        return
    if 'peaks' in sys.argv[1:]:
        for folder in ('core-scale','core-double','core-three'):
            for path in sorted((Path('out')/folder).glob('*.png')):
                parts = path.stem.split('-')
                if folder=='core-scale':
                    txt = path.with_suffix('.txt')
                    level = parts[1] if parts[0]=='40' else 'H' if parts[1] in ('byte','kanji') else 'L'
                else:
                    txt = path.parent/(parts[0]+'.txt')
                    level = parts[1] if folder=='core-double' else parts[-1]
                t,h = txt.read_text(encoding='utf8').splitlines()[:2]
                yield path,t,bytes.fromhex(h),level
        return
    if 'cores' in sys.argv[1:]:
        for folder,source in [('core-bits','core'),('core-family','core-family')]:
            text,raw = (Path('out')/source/'input.txt').read_text(encoding='utf8').splitlines()
            for path in sorted((Path('out')/folder).glob('*.png')):
                yield path,text,bytes.fromhex(raw),path.stem[-1]
        return
    if family:=fixed_family():
        base = family.OUT
        for tag in family.TARGETS:
            t,r = (base/(tag+'-input.txt')).read_text().split('\n')[:2]
            for choice in ('old','byte','new'):
                yield base/(tag+'-'+choice+'.png'),t,bytes.fromhex(r),'L'
        return
    if 'parallel' in sys.argv[1:]:
        base = Path('out/parallel-word')
        t,r = (base/'input.txt').read_text().split('\n')[:2]
        for tag in ('old','new'):
            yield base/(tag+'.png'),t,bytes.fromhex(r),'L'
        return
    if 'declared' in sys.argv[1:]:
        for stem in ('thai-utf8','thai'):
            path = Path('out/record-counts')/(stem+'.png')
            t,r = path.with_suffix('.txt').read_text().splitlines()[:2]
            yield path,t,bytes.fromhex(r),'H'
        for src,t,_,e in text_cases():
            path = Path('out/declared-text')/src.name
            t1,r = path.with_suffix('.txt').read_text().splitlines()[:2]
            assert t==t1
            yield path,t,bytes.fromhex(r),e
        for e,tag in [('Q','both')]+[(e,'max') for e in 'LMQH']:
            for suffix in ('utf8','short'):
                path = Path(f'out/declared-text/{e}-{tag}-{suffix}.png')
                t,r = path.with_suffix('.txt').read_text().splitlines()[:2]
                yield path,t,bytes.fromhex(r),e
        return
    if 'text' in sys.argv[1:]:
        yield from text_cases()
        return
    for folder,count in (('gap-multi',18),('first-two',1),('two-lengths',6)):
        pairs = sorted((Path('out')/folder).glob('*-paired.png'))
        if folder=='two-lengths':
            pairs = [p for p in pairs if '-M-' not in p.name]
        assert len(pairs)==count
        for paired in pairs:
            stem = paired.name.removesuffix('-paired.png')
            previous = paired.with_name(stem+'-previous.png')
            t,r = paired.with_suffix('.txt').read_text().splitlines()[:2]
            assert previous.with_suffix('.txt').read_text().splitlines()[:2]==[t,r]
            if folder=='gap-multi':
                level = 'Q' if stem=='k46-b1' else 'H' if stem in ('k48-b1','k49-b1','k50-b1') else 'L'
            else:
                level = stem.split('-')[1]
            for path in (previous,paired):
                yield path,t,bytes.fromhex(r),level

    pairs = sorted(Path('out/prefixed').glob('[0-9]*-previous.png'))
    assert len(pairs)==5
    for previous in pairs:
        path = previous.with_name(previous.name.replace('-previous','-prefixed'))
        t,r = path.with_suffix('.txt').read_text().splitlines()[:2]
        assert previous.with_suffix('.txt').read_text().splitlines()[:2]==[t,r]
        for image in (previous,path):
            yield image,t,bytes.fromhex(r),previous.name.split('-')[1]


def image_count():
    if 'implicit' in sys.argv[1:]:
        return 46
    if 'raw' in sys.argv[1:]:
        return 50
    if 'curve' in sys.argv[1:]:
        return 102
    if 'peaks' in sys.argv[1:]:
        return 62
    if 'cores' in sys.argv[1:]:
        return 12
    if family:=fixed_family():
        return 3*len(family.TARGETS)
    if 'parallel' in sys.argv[1:]:
        return 2
    if 'declared' in sys.argv[1:]:
        return 29
    return 17 if 'text' in sys.argv[1:] else 60


def cpp(wheel):
    # Run each native extension in a fresh interpreter on CPython 3.12 x86-64 Linux.
    with TemporaryDirectory(dir=TMP) as tmp, ZipFile(wheel) as archive:
        for name in archive.namelist():
            if name.startswith('zxingcpp') and name.endswith(('.py','.so')):
                assert '..' not in Path(name).parts
                archive.extract(name,tmp)
        sys.path.insert(0,tmp)
        import zxingcpp as z
        assert Path(z.__file__).resolve().is_relative_to(Path(tmp).resolve())
        hits = 0
        for path,t,r,level in cases():
            image = Image.open(path).convert('L')
            out = z.read_barcode(image,formats=z.BarcodeFormat.QRCode,
                                 text_mode=z.TextMode.Plain,is_pure=True)
            assert out and out.valid and (out.text,out.bytes,out.ec_level)==(t,r,level),path
            hits += 1
        assert hits==image_count()
        print(wheel.name,hits,'text, level and bytes',flush=True)


NODE = r"""
const {BitMatrix, Decoder} = require(process.argv[1]);
for (const line of require('node:fs').readFileSync(0,'utf8').trim().split('\n')) {
  const n=Math.sqrt(line.length), bits=new BitMatrix(n);
  for (let i=0;i<line.length;i++) if (line[i]==='1') bits.set(i%n,Math.floor(i/n));
  try {
    const result=new Decoder().decode(bits);
    console.log(result.level+' '+Buffer.from(result.content).toString('base64'));
  } catch (err) { console.log(err.name); }
}
"""


def modules(path):
    pixels = Image.open(path).convert('L')
    assert pixels.width==pixels.height and pixels.width%6==0
    # Six pixels per module, quiet zone of four modules on every side.
    pts = range(27,pixels.width-24,6)
    return ''.join('1' if pixels.getpixel((x,y))<128 else '0' for y in pts for x in pts)


def grids():
    images = list(cases())
    assert len(images)==image_count()
    data = ''.join(modules(p)+'\n' for p,_,_,_ in images).encode()
    def check(name,cmd):
        lines = check_output(cmd,input=data).splitlines()
        bad = []
        for (path,t,_,level),line in zip(images,lines,strict=True):
            if (sys.argv[1:]==['parallel'] or fixed_family()) and name.startswith('java-'):
                assert line==b'FormatException',(name,line[:80])
            if len(line.split())==1:
                assert sys.argv[1:2] not in (['cores'],['peaks'],['curve'],['raw'])
                bad.append(path.stem)
                print(name,path.name,line.decode(),flush=True)
                continue
            e,value = line.split()
            if sys.argv[1:2] in (['cores'],['peaks'],['curve'],['raw']) and name.startswith('java-'):
                assert '∥' in t and e.decode()==level
                expected_text = t.replace('∥','‖')
                if sys.argv[1:2]==['curve']:
                    assert ('€¤' in t)==path.stem.startswith(('81-','82-'))
                    expected_text = expected_text.replace('€¤','�恪�')
                if sys.argv[1:2]==['raw']:
                    expected_text = expected_text.replace('€¤','�恪�')
                assert b64decode(value).decode()==expected_text,path
            if e.decode()!=level or b64decode(value).decode()!=t:
                bad.append(path.stem)
                print(name,path.name,'text mismatch',flush=True)
        expected = []
        if 'text' in sys.argv[1:] and name.startswith('@nuintun'):
            expected = ['museum','8-L','9-M','12-Q','14-H','26-H','L-short','M-short',
                        'Q-short','H-short','hole-19','hole-20','hole-21']
        if (sys.argv[1:]==['parallel'] or fixed_family()) and name.startswith('java-'):
            expected = [p.stem for p,_,_,_ in images]
        if sys.argv[1:2] in (['cores'],['peaks'],['curve'],['raw']) and name.startswith('java-'):
            expected = [p.stem for p,_,_,_ in images]
        if sys.argv[1:]==['implicit']:
            expected = [p.stem for p,_,_,_ in images if name.startswith('java-') or p.stem.endswith('-new')]
        assert bad==expected,(name,bad)
        print(name,len(lines)-len(bad),'of',len(images),'text and level',flush=True)
    for name in ('java-2.3.0.jar','java-3.5.3.jar'):
        check(name,['java','-Xmx128m','-cp',TMP/name,'ReaderCheck.java'])
    with TemporaryDirectory(dir=TMP) as tmp, tarfile.open(TMP/'qrcode-5.1.0.tgz') as archive:
        for item in archive:
            if item.isfile() and item.name.startswith('package/cjs/') and item.name.endswith('.cjs'):
                archive.extract(item,tmp,filter='data')
        entry = Path(tmp).resolve()/'package/cjs/index.cjs'
        check('@nuintun/qrcode 5.1.0',['node','--max-old-space-size=128','-e',NODE,entry])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    fetch = sys.argv[1:]==['fetch']
    packages(fetch)
    if sys.argv[1:] in ([],['implicit'],['cores'],['peaks'],['curve'],['raw'],['text'],['declared'],['parallel'],['nine'],['ten'],['low'],['eleven'],['limit'],['seed'],['seam']):
        if sys.argv[1:2] in (['nine'],['ten'],['low'],['eleven'],['limit'],['seed'],['seam']):
            print('Testing fixed inputs for',sys.argv[1],flush=True)
        elif 'raw' in sys.argv[1:]:
            print('Testing 50 peak-three images at raw byte limits',flush=True)
        elif 'curve' in sys.argv[1:]:
            print('Testing 30 length optima and 72 boundary images',flush=True)
        elif 'peaks' in sys.argv[1:]:
            print('Testing 62 peak-two and peak-three images',flush=True)
        elif 'implicit' in sys.argv[1:]:
            print('Testing 23 pairs with and without explicit declarations',flush=True)
        elif 'cores' in sys.argv[1:]:
            print('Testing 12 isolated block examples',flush=True)
        elif 'parallel' in sys.argv[1:]:
            print('Testing the two fixed-byte parallel-sign symbols',flush=True)
        elif 'text' in sys.argv[1:]:
            print('Testing ten text-only results, four area records and three lengths',flush=True)
        elif 'declared' in sys.argv[1:]:
            print('Testing 17 declared encodings, five maximum-saving pairs and a Thai notice pair',flush=True)
        else:
            print('Testing 18 lead pairs, seven two-version pairs and five prefix pairs',flush=True)
        grids()
        for name in PACKAGES:
            if name.endswith('.whl'):
                run([sys.executable,'-B',__file__,*sys.argv[1:],name],check=True)
    elif not fetch:
        name = sys.argv[-1]
        assert name in PACKAGES and name.endswith('.whl')
        cpp(TMP/name)
