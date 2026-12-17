"""Adversarial raw-byte and pinned-reader checks around the Shift JIS threshold."""
from collections import Counter
from io import BytesIO
import json
from subprocess import check_output

from PIL import Image
import zxingcpp

import emit
from guess import agrees, admissible
from mappings import clean, units
from optimize import HEADER
from text_classes import witness

GUESS = r'''
const U=require('@zxing/library/cjs/core/common/StringUtils').default
if (process.versions.node!=='24.22.3' || require('@zxing/library/package.json').version!=='0.23.0') throw Error()
if (U.ASSUME_SHIFT_JIS) throw Error()
let n=0
for(let p=0;p<=14;p++)for(let b=161;b<224;b++)
 for(let pos=0;pos<=p;pos++){
  const buf=new Uint8Array(p+1).fill(97)
  buf[pos]=b
  const ok = U.guessEncoding(buf,null)==='SJIS'
  if(ok!==(p<=9 && (b<=191||b===215))) throw Error(JSON.stringify([p,b,pos]))
  n++
 }
console.log(n)
'''
READ = r'''
const D=require('@zxing/library/cjs/core/qrcode/decoder/Decoder').default
process.stdout.write(JSON.stringify(JSON.parse(require('node:fs').readFileSync(0,'utf8')).map(x=>{
 const z=new D().decodeBooleanArray(x)
 if(z.getECLevel()!=='L') throw Error()
 return z.getText()
})))
'''

def verify():
    chars={}
    ascii_bytes=set()
    for i in range(65536):
        c=chr(i)
        if not clean(c):
            continue
        x=units(c).get(20)
        if x and len(x)==1:
            if len(c.encode())==3:
                chars[x[0]]=c
            else:
                assert c.isascii() and c.encode()==x
                ascii_bytes.add(i)
    assert set(chars)==set(range(161,224))
    assert ascii_bytes==set(range(32,127))
    print('Reversible Shift JIS singletons',len(chars),len(ascii_bytes),flush=True)
    n=0
    for b in chars:
        for p in range(15):
            for pos in range(p+1):
                x=b'a'*pos+bytes([b])+b'a'*(p-pos)
                ok=p<=9 and (b<=191 or b==215)
                assert agrees(x,-20)==ok
                if p>=10:
                    assert not admissible(-20,[(0,4,w)for w in [x[:pos],x[pos:pos+1],x[pos+1:]]if w])
                n+=1
    assert n==int(check_output(['node','-e',GUESS]))
    print('Heuristic and JS guesses checked',n,flush=True)
    pairs=[]
    for b,c in chars.items():
        for p in (9,10):
            for pos in (0,p//2,p):
                raw=b'a'*pos+bytes([b])+b'a'*(p-pos)
                text='a'*pos+c+'a'*(p-pos)
                ok=p<=9 and (b<=191 or b==215)
                pairs.append(([(0,4,raw)],text,ok))
    for p in range(8,15):
        hist=(0,0,p,0,1,0)
        for j in range(3):
            bits,kind,text,plan=witness(hist,j)
            assert bits==HEADER[4][j]+8*(p+1+(p>=10))
            assert len(emit.stream((1,10,27)[j],plan))==bits
            if j==0:
                pairs.append((plan,text,True))
    for b in chars:
        pairs.append(([(0,4,bytes([b])),(0,4,b'a'*10)],chars[b]+'a'*10,False))
    matrices=[]
    cpp=[]
    for plan,text,ok in pairs:
        raw=b''.join(x for _,_,x in plan)
        png=emit._make(emit.stream(1,plan),'L',1)
        image=Image.open(BytesIO(png)).convert('L')
        z=zxingcpp.read_barcode(image,formats=zxingcpp.BarcodeFormat.QRCode,text_mode=zxingcpp.TextMode.Plain,is_pure=True)
        assert z.valid and z.bytes==raw and z.ec_level=='L'
        cpp.append(z.text)
        centers=range(emit.BORDER*emit.BOX+emit.BOX//2,image.width-emit.BORDER*emit.BOX,emit.BOX)
        px=image.load()
        matrices.append([[px[x,y]<128 for x in centers]for y in centers])
    js=json.loads(check_output(['node','-e',READ],input=json.dumps(matrices).encode()))
    seen=Counter()
    for (plan,text,ok),a,b in zip(pairs,cpp,js,strict=True):
        assert (a==text and b==text)==ok,(plan,a,b,text,ok)
        seen[(a==text,b==text)]+=1
    print('Pinned image checks',len(js),'(C++, JS)',sorted(seen.items()))
if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify()
