"""Optional Segno 1.6.6 controls on the four sharp area examples."""
from io import BytesIO
from pathlib import Path

from PIL import Image
import segno
import zxingcpp

from emit import verify


def check():
    assert segno.__version__=='1.6.6'
    folder = Path(__file__).resolve().parent/'out'/'core-cycle'
    for stem,raw_v,text_v in [('L-411',22,28),('M-285',22,27),('Q-171',21,27),('H-118',21,27)]:
        t,h = (folder/f'{stem}.txt').read_text(encoding='utf8').splitlines()
        r = bytes.fromhex(h)
        level = stem[0]
        lines = (folder/f'{stem}-new.segments').read_text(encoding='ascii').splitlines()
        parts = [(bytes.fromhex(w),int(m)) for a,m,w in map(str.split,lines) if a=='0']
        assert len(parts)==len(lines) and b''.join(w for w,m in parts)==r
        for key,data,v in [('raw',r,raw_v),('text',t,text_v),('segments',parts,20)]:
            qr = segno.make_qr(data,error=level,boost_error=False,eci=False)
            buf = BytesIO()
            qr.save(buf,kind='png',scale=6,border=4)
            image = Image.open(BytesIO(buf.getvalue())).convert('L')
            decoded = zxingcpp.read_barcode(image,text_mode=zxingcpp.TextMode.Plain,is_pure=True)
            assert qr.version==v and decoded and decoded.valid and decoded.ec_level==level
            pair = decoded.text==t,decoded.bytes==r
            assert pair==(key!='raw',key!='text')
            if key=='segments':
                verify(buf.getvalue(),t,r,level,v)
            print(stem,key,qr.designator,'C++ text and bytes',pair)
    print('Both pinned readers verified all four supplied segment plans')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
