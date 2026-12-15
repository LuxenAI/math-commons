"""Text-only controls from two public Java encoders. See PRIOR.md."""
import json
from subprocess import run

import period_l
import period_m
import period_q_all
from compare_java import grids
from emit import READ_JS
from optimize import certify
from quote_threshold import pair


def cases():
    for (y,t,x,_,_),a,b in zip(period_m.CASES,(34,34,35,35,34),(58,55,60,58,56),strict=True):
        yield period_m.example(y,t),'M',y,29,(29,a,True,False),(33,b,True,True)
    for t,y,n in ((11,345,42),(12,350,41)):
        yield period_q_all.example(t),'Q',y,33,None,(33,n,True,True)
    yield period_l.alternate(),'L',438,29,(33,46,False,True),(33,81,True,True)
    yield period_l.example(40,1),'L',433,29,(29,43,False,True),(33,80,True,True)
    yield pair(3,'M')[:2],'M',350,29,None,(29,41,True,True)


def verify():
    for (s,raw),level,y,width,a,b in cases():
        v,plan,_ = certify(s,raw,level)
        assert (plan.bits,17+4*v)==(y,width)
        print('Reference',level,y,'width',width,'payload',len(raw),raw.hex(),flush=True)
        for expected,(name,n,_,matrix,result) in zip((a,b),grids(s,level),strict=True):
            if expected is None:
                assert name=='ZXing' and n is matrix is result is None
                print(name,'WriterException',flush=True)
                continue
            assert result.valid and result.ec_level==level and result.bytes!=raw
            js = run(['node',str(READ_JS)],input=json.dumps(matrix).encode(),
                     capture_output=True,timeout=20)
            js_match = js.returncode==0 and json.loads(js.stdout)==[s,level]
            if js.returncode:
                assert b'FormatException' in js.stderr
            stats = (n,len(result.bytes),result.text==s,js_match)
            print(name,'width / bytes / C++ / JS',stats,
                  'JS exit',js.returncode,result.bytes.hex(),flush=True)
            assert stats==expected


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
