"""Pinned conversions and reader controls at the 39-H to 20-H boundary."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from subprocess import check_output, run
from tarfile import open as archive
from tempfile import TemporaryDirectory

from PIL import Image
import zxingcpp

import emit
from guess import UTF, agrees
from mappings import CODECS, PLAIN, clean, units
from optimize import capacity
import source_eci


OUT = Path('out/record-readers')
JS = r"""
const E=require('@zxing/library/cjs/core/common/CharacterSetECI').default
const S=require('@zxing/library/cjs/core/util/StringEncoding').default
const U=require('@zxing/library/cjs/core/common/StringUtils').default
if (process.versions.node!=='24.22.3' ||
    require('@zxing/library/package.json').version!=='0.23.0') throw Error()
const rows=JSON.parse(require('node:fs').readFileSync(0,'utf8'))
process.stdout.write(JSON.stringify(rows.map(([e,x])=>{
  const b=Buffer.from(x,'hex')
  if(e) return S.decode(b,E.getCharacterSetECIByValue(e).getName())
  const name=U.guessEncoding(b,null)
  return name===U.SHIFT_JIS ? 20 : name===U.UTF8 ? 26 : 0
})))
"""
CPP = r"""
#include "TextDecoder.h"
#include <iostream>
#include <vector>
using namespace ZXing;
int main(){
 std::string x;
 while(std::cin>>x){
  std::vector<uint8_t> bytes;
  for(size_t i=0;i<x.size();i+=2)bytes.push_back(std::stoi(x.substr(i,2),nullptr,16));
  auto cs=TextDecoder::GuessEncoding(bytes.data(),bytes.size(),CharacterSet::ISO8859_1);
  std::cout<<(cs==CharacterSet::Shift_JIS?20:cs==CharacterSet::UTF8?26:0)<<" ";
 }
}
"""


def js(rows):
    return json.loads(check_output(['node','-e',JS],input=json.dumps(rows).encode()))


def cpp_guesses(words):
    """Run the pinned heuristic with the fallback used by Content.cpp."""
    path = source_eci.TEMP/'zxing.tar.gz'
    assert sha256(path.read_bytes()).hexdigest()==source_eci.HASH
    with TemporaryDirectory(dir=source_eci.TEMP) as temp:
        d = Path(temp)
        with archive(path) as tar:
            prefix = 'zxing_cpp-2.3.0/core/src/'
            for ent in tar:
                if ent.isfile() and ent.name.startswith(prefix) and ent.name.endswith(('.h','TextDecoder.cpp')):
                    dst = d/ent.name.removeprefix(prefix)
                    assert dst.resolve().is_relative_to(d.resolve())
                    dst.parent.mkdir(exist_ok=True,parents=True)
                    dst.write_bytes(tar.extractfile(ent).read())
        (d/'probe.cpp').write_text(CPP)
        run(['g++','-std=c++20','-O3','-ffunction-sections','-fdata-sections',
             '-Wl,--gc-sections','TextDecoder.cpp','probe.cpp','-o','probe'],cwd=d,check=True)
        result = check_output([d/'probe'],input='\n'.join(words).encode())
    return list(map(int,result.split()))


def alphabet():
    model = {}
    native = Counter()
    widths = Counter()
    high = defaultdict(dict)
    for i in range(65536):
        c = chr(i)
        if not clean(c):
            continue
        table = units(c)
        for m,x in ((8,table.get(20)),(13,PLAIN.get(c))):
            if x and len(x)==2:
                assert x!=c.encode()
                native[m]+=1
        for e,x in table.items():
            if len(x)==1 or e==20:
                assert (e,x.hex()) not in model
                model[e,x.hex()] = c
                widths[len(c.encode()),len(x)]+=1
                if len(x)==1 and len(c.encode())==3:
                    high[e][x[0]] = c
    assert native=={8:6872,13:7117}
    assert len(model)==10962
    print('Native cells unequal to their UTF-8 word',sorted(native.items()))
    # Probe all single bytes even outside the reversible model. Cover the
    # entire lead ranges of the JS Shift JIS decoder, including CP932.
    items = [(e,f'{i:02x}') for e in sorted({*CODECS,27}) for i in range(256)]
    items += [(20,f'{x:04x}') for x in range(0x8140,0xfcfd)
              if 0x81<=x//256<=0x9f or 0xe0<=x//256<=0xfc]
    assert model.keys() <= set(items)
    extra = Counter()
    for (e,x),j in zip(items,js(items),strict=True):
        c = source_eci.single(e,bytes.fromhex(x))
        if (e,x) in model:
            assert c==j==model[e,x],(e,x,c,j,model[e,x])
        elif c and clean(c) and c==j and ord(c)>127:
            extra[e,len(c.encode()),len(x)//2]+=1
    assert extra=={(27,2,1):96}
    print('Conversion probes',len(items),'model matches',len(model),
          'by (UTF-8 bytes, raw bytes)',sorted(widths.items()))
    print('Other shared non-ASCII mappings (page, UTF-8 bytes, raw bytes)',sorted(extra.items()))
    assert set(high[20])==set(range(161,224))
    print('One-byte three-UTF-8-byte letters by page',sorted((e,len(row)) for e,row in high.items()))
    return high,[bytes.fromhex(x) for e,x in model if e==20 and len(x)==4]


def guesses(doubles):
    words = [bytes([a,b])*191 for a in range(161,224) for b in range(161,224)]
    # UTF-8-like pairs on either side of every double. They expose any
    # trail that changes the classifier. All examples satisfy the budget.
    pairs = bytes.fromhex('c2a1')
    words.extend(pairs*95+x+pairs*95 for x in doubles)
    words.extend(pairs*95+bytes([b])+pairs*95 for b in range(32,127))
    words.extend([bytes.fromhex('c0a1')*190,bytes.fromhex('c1a1')*190,
                  b'\xc0'*381,b'\xc1'*381,b'\xc2'*381])
    codes = [x.hex() for x in words]
    cpp = cpp_guesses(codes)
    js_codes = js([(0,x) for x in codes])
    for raw,a,b in zip(words,cpp,js_codes,strict=True):
        text = raw.decode('shift_jis')
        assert len(raw)<=382 and len(text.encode())>=1140
        assert a==b==(26 if UTF.fullmatch(raw) else 20)
        assert agrees(raw,-20)==(a==20)
    print('Shift JIS vs UTF-8 heuristic',len(words),'both readers',sorted(Counter(cpp).items()))


def reject(raw):
    """Check the negative PNG in both readers, including C0 and C1 starts."""
    text = raw.decode('shift_jis')
    assert UTF.fullmatch(raw) and not agrees(raw,-20)
    png = emit._make(emit.stream(20,[(0,4,raw)]),'H',20)
    image = Image.open(BytesIO(png)).convert('L')
    z = zxingcpp.read_barcode(image,formats=zxingcpp.BarcodeFormat.QRCode,
                              text_mode=zxingcpp.TextMode.Plain,is_pure=True)
    assert z.valid and z.bytes==raw and z.ec_level=='H' and z.text!=text
    k = emit.BORDER*emit.BOX
    centers = range(k+emit.BOX//2,image.width-k,emit.BOX)
    px = image.load()
    modules = [[px[x,y]<128 for x in centers] for y in centers]
    j,level = json.loads(check_output(['node',str(emit.READ_JS)],input=json.dumps(modules).encode()))
    assert level=='H' and j!=text
    if raw[0]<194:
        assert '\ufffd' in j and '\ufffd' in z.text
    else:
        assert j==z.text==raw.decode()
    (OUT/f'rejected-{raw[0]:02x}-{len(raw)}.png').write_bytes(png)


def images(high):
    cases = []
    for e,row in sorted(high.items()):
        chars = ''.join(c for b,c in sorted(row.items()))
        text = (chars*381)[:381]
        cases.append((f'page-{e}',e,text))
    cases += [('implicit',0,'ｶ'*382),
              ('implicit-2-double',0,'漢'+'ｶ'*378+'茗'),
              ('implicit-3-ascii',0,'ｶ'*379+'a\\~'),
              ('implicit-c0',0,'ﾀ'*381),
              ('implicit-c1',0,'ﾁ'*381),
              ('explicit-double',20,'ｶ'*379+'漢')]
    for b in (192,193,194):
        raw = bytes([b,161])*190
        cases.append((f'explicit-{b:02x}',20,raw.decode('shift_jis')))
        reject(raw)
    reject(bytes.fromhex('c2a1')*191)
    for tag,e,text in cases:
        raw = text.encode(CODECS[e or 20])
        if not e:
            assert agrees(raw,-20)
        canonical = text.encode()
        assert 1140<=len(canonical)<=1146
        for v,page,body in ((39,0,canonical),(20,e,raw)):
            plan = [(page,4,body)]
            bits = len(emit.stream(v,plan))
            assert capacity(v-1,'H')<bits<=capacity(v,'H')
            png = emit.render(text,body,'H',v,plan)
            (OUT/f'{tag}-{v}-H.png').write_bytes(png)
        print(tag,'scalars',len(text),'bytes',len(canonical),'to',len(raw),'both readers',flush=True)
    print('Image checks',2*len(cases),'positive, 4 negative')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    high,doubles = alphabet()
    guesses(doubles)
    images(high)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
