"""Exact-fit Thai text, all record rows and cases at the guessing boundary."""
from csv import DictReader

import emit
import prefixed
import record_counts
import text_proof
import text_qr
from optimize import capacity

OUT = record_counts.OUT
THAI = 'ที่มุมแลกเปลี่ยนหนังสือของชุมชนแห่งนี้ทุกคนสามารถเลือกหนังสือที่สนใจกลับไปอ่านที่บ้านได้โดยไม่ต้องลงทะเบียนหรือเสียค่าใช้จ่ายและเมื่ออ่านจบแล้วจะนำมาคืนที่เดิมหรือส่งต่อให้เพื่อนนักอ่านก็ได้ หากคุณมีหนังสือสภาพดีที่อยากแบ่งปันลองนำมาวางไว้บนชั้นพร้อมกับเขียนเล่าลงบนที่คั่นหนังสือว่าทำไมคุณถึงชอบเล่มนั้นเพราะคำแนะนำเพียงไม่กี่คำของคุณอาจช่วยให้ใครสักคนค้นพบหนังสือเล่มโปรดเล่มใหม่'


def thai():
    OUT.mkdir(exist_ok=True,parents=True)
    raw = THAI.encode()
    assert len(THAI)==381 and len(raw)==1141
    assert record_counts.record(THAI,True)==(13,THAI.encode('iso8859_11'))
    src,plan,_ = prefixed.first(THAI,raw,'H')
    assert (src,plan.bits)==(39,9148)
    # Also label the UTF-8 control for readers defaulting to Latin-1.
    source = emit.render(THAI,raw,'H',39,[(26,4,raw)])
    qr = text_qr.first(THAI,'H',declared=True)
    assert qr.version==20 and qr.plan.bits==capacity(20,'H')==3080
    assert qr.raw==THAI.encode('iso8859_11')
    for name,data,image in [('thai-utf8',raw,source),('thai',qr.raw,qr.png)]:
        (OUT/(name+'.txt')).write_text(THAI+'\n'+data.hex()+'\n')
        (OUT/(name+'.png')).write_bytes(image)
    doc = text_proof.record(THAI,'H',True,qr)
    assert doc['bits_proved_in_band'] and doc['version_proved']
    text_proof.save(OUT/'thai.json',doc)
    assert text_proof.replay(OUT/'thai.json',OUT/'thai.png')==doc
    print('Thai notice H 39 to 20, 381 scalars, 1141 to 381 bytes, exact fit',flush=True)


def compare():
    with (OUT/'counts.csv').open() as a,(OUT/'independent.csv').open() as b:
        count = 0
        for row,other in zip(DictReader(a),DictReader(b),strict=True):
            assert (row['scalars'],row['utf8_bytes'])==(other['N'],other['U'])
            for ours,theirs in [('default_total','default'),('declared_total','declared'),
                                ('implicit_only_sjis','implicit_only'),('excluded_by_guess','bad_utf')]:
                assert row[ours]==other[theirs]
                count += 1
    assert count==36
    print('All 36 counts match',flush=True)


def examples():
    for n,u in [(380,1140)]+[(381,u) for u in range(1140,1144)]+[(382,u) for u in range(1140,1147,2)]:
        d = 3*n-u
        text = 'Α'*d+'€'*(n-d) if n<382 else 'a'*(d//2)+'ｶ'*(n-d//2)
        assert len(text.encode())==u and len(text)==n
        assert record_counts.record(text) is not None
        assert bool(record_counts.record(text,True))==(n<382)
        a = prefixed.first(text,text.encode(),'H')[0]
        b = text_qr.first(text,'H').version
        assert (a,b)==(39,20)
        print(n,u,'H',a,'to',b,'both readers passed',flush=True)
    for label,text,want in [('blocked','ﾂ｡'*191,(39,21)),('allowed','｡ﾂ'*191,(39,20)),
                            ('digits','ｶ'*378+'123456',(38,20))]:
        a = prefixed.first(text,text.encode(),'H')[0]
        qr = text_qr.first(text,'H')
        assert (a,qr.version)==want
        assert bool(record_counts.record(text))==(label=='allowed')
        (OUT/(label+'.png')).write_bytes(qr.png)
        (OUT/(label+'.txt')).write_text(text+'\n'+qr.raw.hex()+'\n')
        print(label,a,'to',qr.version,qr.plan.bits,'both readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    thai()
    compare()
    examples()
