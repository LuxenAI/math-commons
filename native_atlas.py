"""Combine the exact price tables into a standalone offline selector."""
from base64 import b64encode
from csv import DictReader, writer
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from optimize import capacity

OUT = Path(__file__).resolve().parent/'out'
DATA = OUT/'native-prices.csv'
PAGE = OUT/'native-prices.html'


def load():
    rows = {}
    for folder in ('native-middle','native-cut'):
        with (OUT/folder/'prices.csv').open(encoding='ascii') as f:
            for row in DictReader(f):
                if row.get('one_bit_required')=='1':
                    continue
                e = row['level']
                v,n,x,u,y = (int(row[k]) for k in ('aligned','cells','X','best','Y'))
                assert (e,v) not in rows
                assert 1<=u<=v<=40 and (u<v)==(y<x)
                assert (v==1 or capacity(v-1,e)<x) and x<=capacity(v,e)
                assert (u==1 or capacity(u-1,e)<y) and y<=capacity(u,e)
                assert 13*n<=y
                area = 1-Fraction(4*u+17,4*v+17)**2
                rows[e,v] = n,x,u,y,area
    assert len(rows)==160
    for e,first,peak,drop in zip('LMQH',(12,14,17,19),(39,38,38,39),(14,13,12,11)):
        improved = [v for v in range(1,41) if rows[e,v][2]<v]
        assert improved==list(range(first,41))
        assert max(v-rows[e,v][2] for v in improved)==drop
        assert max((rows[e,v][-1],v) for v in improved)[1]==peak
        print(e,'reductions',len(improved),'first',first,'max drop',drop,'max area at',peak)
    return rows


STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f6f7f5;color:#142f31;
font:16px/1.44 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1170px;margin:auto;padding:20px 24px 44px}h1{font-size:clamp(25px,3vw,36px);
letter-spacing:-.04em;margin:0}header{display:flex;align-items:center;gap:16px;justify-content:space-between}
a{color:#006353;font-weight:600;text-underline-offset:3px}p{margin:10px 0 18px}
.deck{position:sticky;top:0;z-index:2;padding:6px 0;background:#f6f7f5}
article{display:none;align-items:center;gap:12px;background:#103e3c;color:white;border-radius:15px;
grid-template-columns:1.2fr 1.4fr 1fr .9fr;padding:18px 23px}article a{color:#9aefdb}
article small,article b,article span{display:block}article small{color:#a4ded1}
article b{font-size:clamp(19px,2vw,27px);letter-spacing:-.025em}article span{font-size:14px}
.grids{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:12px}
section{border:1px solid #d3dfd9;border-radius:16px;padding:14px;background:#fff;min-width:0}
h2{font-size:16px;display:flex;justify-content:space-between;margin:0 0 9px;align-items:center}
h2 small{color:#466465;font-weight:500}.cells{display:grid;grid-template-columns:repeat(10,1fr);gap:4px}
label{position:relative;text-align:center;font-weight:700;border-radius:6px;padding:4px 0}
label span{display:block;font-size:12px;font-weight:500}
label:has(:checked){outline:3px solid #f19c40;outline-offset:1px;z-index:1}
label:has(:focus-visible){outline:3px dashed #cb5500}label:hover{box-shadow:inset 0 0 0 2px #195455}
input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}
.q0{background:#eff1f1;color:#505e5e}.q1{background:#d2efe6}.q2{background:#91dbc6}
.q3{background:#3aa88f;color:#052926}.q4{background:#006759;color:white}
footer{font-size:14px;color:#486065;margin-top:18px}footer p{margin:7px 0}
@media(max-width:965px){.grids{grid-template-columns:1fr}article{grid-template-columns:1fr 1fr}}
@media(max-width:580px){main{padding:12px 9px}header{display:block}section{padding:8px}
article{padding:11px;gap:6px}article small,article span{font-size:12px}
article b{font-size:17px}.cells{gap:3px}label{font-size:14px;padding:6px 0}label span{font-size:11px}}
"""


def uri(path,mime):
    return 'data:'+mime+';base64,'+b64encode(path.read_bytes()).decode()


def build():
    rows = load()
    with DATA.open('w',encoding='ascii',newline='') as file:
        out = writer(file,lineterminator='\n')
        out.writerow(('level','aligned_version','input_cells','aligned_bits','minimum_version',
                      'minimum_bits','versions_saved','area_saved_percent','spare_bits'))
        for e in 'LMQH':
            for v in range(1,41):
                n,x,u,y,a = rows[e,v]
                out.writerow((e,v,n,x,u,y,v-u,f'{100*float(a):.6f}',capacity(u,e)-y))
    cards,styles,groups = [],[],[]
    downloads = 0
    for e in 'LMQH':
        buttons = []
        count = 0
        for v in range(1,41):
            n,x,u,y,area = rows[e,v]
            key = f'{e}-{v}'
            count += u<v
            band = (v-u+3)//4
            delta = '−'+str(v-u) if v>u else '·'
            checked = ' checked' if key=='L-26' else ''
            buttons.append(f'<label class="q{band}"><input type="radio" name="pick" id="{key}"'
                           f' aria-label="{v}-{e} to {u}-{e}, {y} bits"{checked}>{v}<span>{delta}</span></label>')
            styles.append(f'main:has(#{key}:checked) .pick-{key}'+'{display:grid}')
            folder = 'native-middle' if v<=27 else 'native-cut'
            root = OUT/folder
            pair = []
            for label,title in [('aligned','Aligned'),('best','Best')]:
                pic = root/f'{key}-{label}.png'
                if pic.is_file():
                    pair.append(f'<a download="{pic.name}" href="{uri(pic,"image/png")}">{title} PNG</a>')
            assert len(pair) in (0,2)
            downloads += len(pair)
            detail = ' · '.join(pair) if pair else f'{2*n:,} raw bytes'
            cards.append(f"""<article class="pick-{key}">
<div><small>QR version</small><b>{v}-{e} → {u}-{e}</b><span>Side {4*v+17} → {4*u+17} modules</span></div>
<div><small>Aligned → minimum bits</small><b>{x:,} → {y:,}</b><span>{capacity(u,e)-y:,} spare bits in {u}-{e}</span></div>
<div><small>Grid area saved</small><b>{100*float(area):.2f}%</b><span>{x-y:,} fewer bits</span></div>
<div><small>Witness</small><b>{n} cells</b><span>{detail}</span></div></article>""")
        groups.append(f'<section><h2>Correction {e}<small>{count} reductions</small></h2>'
                      f'<div class="cells">{"".join(buttons)}</div></section>')
    assert downloads==18
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>QR Model 2 · Minimum declared prices</title><style>{STYLE}{''.join(styles)}</style>
<main><header><h1>How small can each QR version get?</h1>
<a download="{DATA.name}" href="{uri(DATA,'text/csv')}">Save all 160 rows</a></header>
<p>Pick a starting version. Each tile shows the number of versions saved at that correction level.
A dot means the version stays the same. Darker tiles save more versions.</p>
<div class="deck">{''.join(cards)}</div><div class="grids">{''.join(groups)}</div>
<footer><p><b>Scope.</b> These are minimum prices over eligible inputs at each starting version.
The aligned bit count and length describe one input that attains the minimum.
Both plans use character-set declarations, preserve the same Unicode text and raw C++ bytes,
and keep the correction level fixed.</p>
<p>The two readers agree after each character in the aligned plan. The competing plan lets
C++ finish up to four characters ahead of JavaScript before both agree at the end.
Prices exclude padding. Areas exclude the quiet zone. The synthetic examples use
zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0. Both Java controls change · to ・ on
the downloadable pairs.</p></footer></main></html>"""
    PAGE.write_text(page,encoding='utf8')
    print('Verified',len(cards),'rows and',downloads,'embedded images',
          sha256(PAGE.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build()
