"""Largest version drops on repairing a failed unmarked Latin-1 Byte guess."""
from pathlib import Path

import emit
from declared_gap import upper,DROPS,REPEAT
from guess import admissible
from guess_floor import price
from mappings import units,PLAIN,HANZI,SHARED
from optimize import capacity
from text_proof import record,save,replay
from text_qr import first,payload,route


def verify(out):
    upper()
    out.mkdir(exist_ok=True,parents=True)
    assert PLAIN['·']==b'\xa1\xa4' and PLAIN['ⅰ']==b'\xa2\xa1'
    assert 'ⅰ' not in HANZI and 'ⅰ' not in SHARED and units('ⅰ')=={26:'ⅰ'.encode()}
    assert 'Ã' not in PLAIN and 20 not in units('Ã')
    assert 'Ã·'.encode('latin1')=='÷'.encode()
    for e,n in REPEAT.items():
        k = n-1
        text = 'Ã·'+'ⅰ'*k
        failed = route(text,2,-3)
        assert failed.bits==56+13*k and not admissible(-3,failed.segments)
        assert failed.segments==((0,4,b'\xc3\xb7'),(0,13,PLAIN['ⅰ']*k))
        qr = first(text,e,declared=True)
        assert qr.plan.bits==failed.bits+5==61+13*k
        assert qr.plan.segments==((0,4,b'\xc3'),(0,13,PLAIN['·']+PLAIN['ⅰ']*k))
        assert admissible(-3,qr.plan.segments)
        v,w = qr.version,qr.version+DROPS[e]
        assert 27<=v<w<=40
        # Explicit paths force each ⅰ through UTF-8 Byte. Chopping
        # off one or both initial characters saves at most 16 data
        # bits and opens at least one additional segment in wide bands.
        explicit = route(text,2,-2,True)
        assert explicit.bits==64+24*k
        assert explicit.segments==((26,4,text.encode()),)
        assert capacity(w-1,e)<explicit.bits<=capacity(w,e)
        assert capacity(v-1,e)<qr.plan.bits<=capacity(v,e)
        for b,h in enumerate((9,26,40)):
            minimum = price(text,b,True)
            if b<2:
                assert minimum>capacity(h,e)
            else:
                assert minimum==qr.plan.bits
        old = emit.render(text,payload(explicit),e,w,explicit.segments)
        (out/f'{e}-control.png').write_bytes(old)
        (out/f'{e}-control.txt').write_text(text+'\n'+text.encode().hex()+'\n',encoding='utf8')
        proof,image = out/f'{e}.json',out/f'{e}.png'
        image.write_bytes(qr.png)
        doc = record(text,e,True,qr)
        assert doc['version_proved'] and doc['bits_proved_in_band']
        save(proof,doc)
        assert replay(proof,image)==doc
        print(e,k,'failed',failed.bits,'repaired',qr.plan.bits,'explicit',explicit.bits,
              'versions',w,'to',v,'both readers passed',flush=True)


if __name__=='__main__':
    from argparse import ArgumentParser
    cli = ArgumentParser()
    cli.add_argument('out',type=Path)
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(cli.parse_args().out)
