"""Replay every eligible ECI word and adversarial implicit guesses."""
from collections import defaultdict
from emit import render
from mappings import clean,units
from guess import agrees
from text_qr import first
import prefixed


def pages():
    words = defaultdict(dict)
    for n in range(65536):
        c = chr(n)
        if clean(c) and c not in '\ufeff\ufffd':
            for e,x in units(c).items():
                if len(x)==1 or e==20:
                    words[e][c] = x
    total = 0
    for e,page in sorted(words.items()):
        if not any(len(x)==1 and len(c.encode())==3 for c,x in page.items()):
            continue
        # Isolate 600 pairs per render, at most 1200 bytes in 39-H.
        count = 0
        chars = ''.join(page)
        for i in range(0,len(chars),600):
            text = chars[i:i+600]
            raw = b''.join(page[c] for c in text)
            render(text,raw,'H',39,[(e,4,raw)])
            count += 1
            total += 1
        print('ECI',e,'words',len(chars),'reader pairs',count,flush=True)
    print('Alphabet images',total,flush=True)


def examples():
    k = 'ｶ'
    ambiguous = bytes.fromhex('c2a1').decode('shift_jis')
    for n,new,declared in [(190,20,20),(191,21,21)]:
        t = ambiguous*n
        assert not agrees(t.encode('shift_jis'),-20)
        assert first(t,'H').version==new
        assert first(t,'H',declared=True).version==declared
        print('Guessed UTF-8',n,'pairs, destination',new,declared,flush=True)
    for n,basesrc in [(3,39),(6,38)]:
        t = k*(380-n//3)+'0'*n
        v,p,_ = prefixed.first(t,t.encode(),'H')
        assert v==basesrc and first(t,'H').version==20
        print('Boundary Numeric',n,'digits',v,'to 20, source bits',p.bits,flush=True)


if __name__=='__main__':
    pages()
    examples()
