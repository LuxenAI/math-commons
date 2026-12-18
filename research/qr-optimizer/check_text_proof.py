"""Compare fractional prices with independent enumeration and verify PNG proofs."""
from itertools import product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import free_floor
import guess_floor
import text_proof
from check_text_qr import CASES, EXAMPLES
from text_qr import first

OUT = Path('out/text-proof')


def check_alignments():
    rng = Random(909)
    texts = [''.join(s) for s in product('0Aa£©漢館馆😀',repeat=3)]
    for _ in range(240):
        texts.append(''.join(rng.choices('0123A:0+a£¥§ß€ｶﾝ館館甲馆☃😀',k=rng.randint(4,23))))
    texts.extend(['0'*177,'A'*138,'a0A'*45,'1A2'*59,'ｶ'*83])
    for text in texts:
        implicit,declared = free_floor.aligned(text)
        for band in range(3):
            e,d = guess_floor.aligned(text,band)
            assert e=={page:price[band] for page,price in implicit.items()}
            assert d==declared[band]
    print('Fractional vs complete segment prices',len(texts)*3,flush=True)


def verify():
    check_alignments()
    OUT.mkdir(parents=True,exist_ok=True)
    common = [(name,e,t) for name,e,t,*_ in EXAMPLES]
    synthetic = [(f'{v}-{e}',e,p+t) for e,v,p,(t,_),_ in CASES]
    for name,e,text in common+synthetic:
        for declared in (True,False):
            qr = first(text,e,declared=declared)
            doc = text_proof.record(text,e,declared,qr)
            assert doc['version_proved'] and doc['bits_proved_in_band']
            target = OUT/(name if declared else name+'-auto')
            proof,png = target.with_suffix('.json'),target.with_suffix('.png')
            text_proof.save(proof,doc)
            png.write_bytes(qr.png)
            assert text_proof.replay(proof,png)==doc
            print(target.name,e,qr.version,qr.plan.bits,'version and bits proved',flush=True)

    t = 'ｶ'*380
    qr = first(t,'H',declared=True)
    doc = text_proof.record(t,'H',True,qr)
    assert doc['version_proved'] and doc['bits_proved_in_band'] and qr.version==20
    text_proof.save(OUT/'record.json',doc)
    (OUT/'record.png').write_bytes(qr.png)
    assert text_proof.replay(OUT/'record.json',OUT/'record.png')==doc
    print('Record H',qr.version,qr.plan.bits,'version and bits proved',flush=True)

    with TemporaryDirectory() as tmp:
        for text,e,bits in [('£aaaaaa','H',76),('ｶ'+'a'*10,'Q',112)]:
            qr = first(text,e)
            doc = text_proof.record(text,e,False,qr)
            assert doc['version_proved'] and doc['bits_proved_in_band'] and doc['bits']==bits
            print('Guess gap closed',repr(text),'version',qr.version,'bits',bits)
        path = Path(tmp)/'report.json'
        png = path.with_suffix('.png')
        for changed in (True,False):
            text_proof.save(path,dict(doc,bits=0) if changed else doc)
            png.write_bytes(qr.png if changed else qr.png[:-1])
            try:
                text_proof.replay(path,png)
            except ValueError as ex:
                assert str(ex)=='Image or proof differs from the reproduced result'
            else:
                raise AssertionError('Changed proof or image was accepted')
    print('Rejected changed report and changed PNG')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
