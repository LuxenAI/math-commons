"""Optional controls with Segno 1.6.6 and the existing shortest path solver."""
from io import BytesIO

from PIL import Image
import segno
import zxingcpp

from emit import verify
from hanzi import choose, plans
from hanzi_bound import SAMPLES
from optimize import band_of, solve


def check():
    assert segno.__version__=='1.6.6'
    for stem,t,e in SAMPLES:
        r,auto,_ = plans(t)
        u,p = choose(auto,e)
        assert solve(t,r,band_of(u)).bits==p.bits
        for key,data in [('text',t),('raw',r),('supplied',[(r,13)])]:
            qr = segno.make_qr(data,error=e,boost_error=False,eci=False)
            buf = BytesIO()
            qr.save(buf,kind='png',scale=6,border=4)
            image = Image.open(BytesIO(buf.getvalue())).convert('L')
            decoded = zxingcpp.read_barcode(image,text_mode=zxingcpp.TextMode.Plain,is_pure=True)
            assert decoded and decoded.valid and decoded.ec_level==e
            pair = decoded.text==t,decoded.bytes==r
            if key=='supplied':
                assert pair==(True,True) and qr.version==u
                verify(buf.getvalue(),t,r,e,u)
            else:
                assert pair==(key=='text',key=='raw')
            print(stem,key,qr.designator,'C++ text and bytes',pair)
    print('Existing solver matched all automatic prices, both readers verified all supplied plans')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
