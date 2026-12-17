"""Control with Segno's text, prescribed byte and supplied native interfaces."""
from io import BytesIO
from pathlib import Path

from PIL import Image
import segno
import zxingcpp

from emit import verify
from hanzi import choose
from native_pair import plans
from optimize import capacity, band_of
from segno.encoder import prepare_data

ROOT = Path(__file__).resolve().parent


def check(inputs=('native-tuned/input','native-tuned-short/input')):
    assert segno.__version__=='1.6.6'
    for source in inputs:
        t,h = (ROOT/'out'/(source+'.txt')).read_text(encoding='utf8').splitlines()
        r = bytes.fromhex(h)
        auto,declared = plans(t,r)
        v,plan = choose(auto,'L')
        k,marked = choose(declared,'L')
        supplied = [(w,m) for _,m,w in plan.segments]
        print(len(t),'cells. Declared optimum',k,marked.bits,'automatic',v,plan.bits)
        for key,data in [('text',t),('raw',r),('supplied',supplied)]:
            qr = segno.make_qr(data,error='L',boost_error=False,eci=True)
            if key=='supplied':
                estimate = prepare_data(data,None,None).bit_length_with_overhead(qr.version,True)
                actual = auto[band_of(qr.version)].bits
                assert actual-estimate==4*sum(m==13 for w,m in supplied)
                print('Supplied automatic selection',qr.designator,'estimate',estimate,
                      'actual',actual,'capacity',capacity(qr.version,'L'))
                qr = segno.make_qr(data,version=v,error='L',boost_error=False,eci=True)
            buf = BytesIO()
            qr.save(buf,kind='png',scale=6,border=4)
            image = Image.open(BytesIO(buf.getvalue())).convert('L')
            z = zxingcpp.read_barcode(image,text_mode=zxingcpp.TextMode.Plain,is_pure=True)
            assert z and z.valid and z.ec_level=='L'
            exact = z.text==t,z.bytes==r
            if key=='supplied':
                assert qr.version==v and exact==(True,True)
                verify(buf.getvalue(),t,r,'L',v)
                repeat = segno.make_qr(data,version=v,error='L',boost_error=False,eci=False)
                assert repeat.matrix==qr.matrix
            else:
                assert exact!=(True,True)
            print('Segno 1.6.6',key,qr.designator,'C++ exact text and bytes',exact)
    print('Supplied native segments passed both readers at independently selected versions.')
    print('ECI on and off produced identical supplied-segment matrices.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
