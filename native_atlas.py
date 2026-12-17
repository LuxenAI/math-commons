"""Combine the exact price tables into a standalone offline selector."""
from base64 import b64encode
from csv import DictReader, writer
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from optimize import capacity

OUT = Path(__file__).resolve().parent/'out'
DATA = OUT/'native-prices.csv'
PAGE = OUT/'native-prices.html'
ARCHIVE = OUT/'native-examples.zip'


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
label.open,.key{box-shadow:inset 0 -4px #ef8f29}
label.grid,.gap{box-shadow:inset 0 -4px #8c7cff}
.proof{grid-column:1/-1;border-top:1px solid #3d6465;padding-top:8px}
.proof strong{color:#a4ded1;margin-right:8px}
.pair{display:none;grid-template-columns:1fr 1fr;gap:12px;padding-top:16px}
figure{margin:0;text-align:center;border:1px solid #d3dfd9;background:white;border-radius:16px;padding:10px}
figcaption{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;color:#365a57}
img{width:auto;max-width:100%;height:auto;image-rendering:pixelated;display:block;margin:0 auto}
.pair a{display:flex;flex-direction:column;justify-content:center;min-height:100%;text-decoration:none}
.pair a:hover{text-decoration:underline}
@media(max-width:580px){.pair{grid-template-columns:1fr}figure{padding:6px}}
footer{font-size:14px;color:#486065;margin-top:18px}footer p{margin:7px 0}
@media(max-width:965px){.grids{grid-template-columns:1fr}article{grid-template-columns:1fr 1fr}}
@media(max-width:580px){main{padding:12px 9px}header{display:block}section{padding:8px}
article{padding:11px;gap:6px}article small,article span{font-size:12px}
article b{font-size:17px}.cells{gap:3px}label{font-size:14px;padding:6px 0}label span{font-size:11px}}
"""


def uri(data,mime):
    return 'data:'+mime+';base64,'+b64encode(data).decode()


def records(rows):
    result = {}
    with (OUT/'native-records.csv').open(encoding='ascii') as f:
        for r in DictReader(f):
            key = r['level'],int(r['aligned_version'])
            assert key not in result
            u,y = rows[key][2:4]
            assert u==int(r['attained_version']) and y==int(r['attained_bits'])
            a = int(r['version_floor'])
            z = r['bit_floor_if_version_settled']
            assert 1<=a<=u and bool(z)==(a==u)
            assert not z or 0<int(z)<=y
            result[key] = a,int(z) if z else None
    assert result.keys()==rows.keys()
    return result


def proof_line(a,u,low,y,e):
    if a<u:
        return 'open',f'Minimum version between {a}-{e} and {u}-{e}'
    if low<y:
        return 'grid',f'Proved minimum version {u}-{e} · {low:,} to {y:,} bits'
    return 'bits',f'Proved minimum {u}-{e} · {y:,} bits'


def build():
    rows = load()
    limits = records(rows)
    selector(rows,limits)


def selector(rows,limits,*,archive=ARCHIVE,data=DATA,page_path=PAGE,strict=False):
    """Build an offline price table with the corresponding attained images."""
    assert len(rows)==len(limits)==160
    grids = sum(a==rows[key][2] for key,(a,z) in limits.items())
    exact = sum(z==rows[key][3] for key,(a,z) in limits.items())
    with data.open('w',encoding='ascii',newline='') as file:
        out = writer(file,lineterminator='\n')
        out.writerow(('level','aligned_version','input_cells','aligned_bits','minimum_version',
                      'minimum_bits','versions_saved','area_saved_percent','spare_bits',
                      'unrestricted_version_floor','unrestricted_bit_floor_if_version_settled'))
        for e in 'LMQH':
            for v in range(1,41):
                n,x,u,y,a = rows[e,v]
                out.writerow((e,v,n,x,u,y,v-u,f'{100*float(a):.6f}',capacity(u,e)-y,*limits[e,v]))
    first = 'M-29' if strict else 'L-26'
    heading = 'How small can a QR get without the middle dot?' if strict else 'How small can each QR version get?'
    lead = 'two' if strict else 'four'
    note = ('These 13,976 eligible native cells exclude the middle dot.' if strict else
            'Both Java controls change · to ・ on\nthe four highlighted area records.')
    cards,styles,groups = [],[],[]
    sheets = []
    with ZipFile(archive) as z:
        sources = {name:z.read(name) for name in z.namelist()}
    assert len(sources)==800
    downloads = 0
    for e in 'LMQH':
        buttons = []
        count = 0
        for v in range(1,41):
            n,x,u,y,area = rows[e,v]
            floor,low = limits[e,v]
            state,summary = proof_line(floor,u,low,y,e)
            key = f'{e}-{v}'
            count += u<v
            band = min(4,v-u) if strict else (v-u+3)//4
            delta = '−'+str(v-u) if v>u else '·'
            checked = ' checked' if key==first else ''
            buttons.append(f'<label class="q{band} {state}" title="{summary}"><input type="radio" name="pick" id="{key}"'
                           f' aria-label="{v}-{e} to {u}-{e}, {y} bits. {summary}"{checked}>{v}<span>{delta}</span></label>')
            styles.append(f'main:has(#{key}:checked) .pick-{key}'+'{display:grid}')
            name = key+'.txt'
            blob = uri(sources[name],'text/plain;charset=utf-8')
            detail = f'<a download="{name}" href="{blob}">Save text and bytes</a>'
            pair = []
            for label,title,k in [('aligned','Aligned',v),('best','Optimized',u)]:
                pic = f'{key}-{label}.png'
                source = uri(sources[pic],"image/png")
                # Both previews use the same two screen pixels per module.
                size = 2*(17+4*k+8)
                pair.append(f'<figure><a download="{pic}" href="{source}">'
                            f'<img alt="{title} QR {k}-{e}" width="{size}" height="{size}" '
                            f'style="width:{size}px" src="{source}">'
                            f'<figcaption>{title} · {k}-{e} · Save PNG</figcaption></a></figure>')
            downloads += len(pair)
            sheets.append(f'<div class="pair pick-{key}">{"".join(pair)}</div>')
            cards.append(f"""<article class="pick-{key}">
<div><small>QR version</small><b>{v}-{e} → {u}-{e}</b><span>Side {4*v+17} → {4*u+17} modules</span></div>
<div><small>Aligned → optimized bits</small><b>{x:,} → {y:,}</b><span>{capacity(u,e)-y:,} spare bits in {u}-{e}</span></div>
<div><small>Grid area saved</small><b>{100*float(area):.2f}%</b><span>{x-y:,} fewer bits</span></div>
<div><small>Witness</small><b>{n} cells</b><span>{detail}</span></div>
<div class="proof {state}"><strong>No lead limit</strong> {summary}</div></article>""")
        groups.append(f'<section><h2>Correction {e}<small>{count} reductions</small></h2>'
                      f'<div class="cells">{"".join(buttons)}</div></section>')
    assert downloads==320
    scope = ('<p><strong>Two-character limit</strong> · The optimized image has the smallest '
             'bit count at the best version when C++ can finish up to two characters ahead of JavaScript. '
             '97 starts admit a smaller grid.</p>\n' if strict else '')
    legend = ('An <span class="key">orange underline</span> marks an open version. ' if grids<160 else '')
    if grids>exact:
        legend += 'A <span class="gap">violet underline</span> marks a proved version with an open bit count.'
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>QR Model 2 · Minimum declared prices</title><style>{STYLE}{''.join(styles)}</style>
<main><header><h1>{heading}</h1>
<a download="{data.name}" href="{uri(data.read_bytes(),'text/csv')}">Save all 160 rows</a></header>
<p>Pick a starting version. Each tile shows the number of versions saved at that correction level.
A dot means the version stays the same. Darker tiles save more versions.
Select an image below the table to save it.</p>
{scope}<p><strong>With no limit on reader lead</strong>, {grids} of 160 minimum versions and {exact} minimum bit counts
are proved. {legend}
The selected pair shows an encoding that works.</p>
<div class="deck">{''.join(cards)}</div><div class="grids">{''.join(groups)}</div>
{''.join(sheets)}
<footer><p><b>Scope.</b> The grid and bit savings compare two actual images. The optimized price is
the minimum over eligible inputs at each starting version with up to {lead} characters of reader lead.
The proof line bounds the minimum over those inputs at unrestricted lead.
The aligned bit count and length describe one input that attains the minimum.
Both plans use character-set declarations, preserve the same Unicode text and raw C++ bytes,
and keep the correction level fixed.</p>
<p>The two readers agree after each character in the aligned plan. Reader lead counts completed
characters by which C++ is ahead of JavaScript before both agree at the end.
Prices exclude padding. Areas exclude the quiet zone. The synthetic examples use
zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0. {note} Other readers may disagree.</p></footer></main></html>"""
    page_path.write_text(page,encoding='utf8')
    print('Verified',len(cards),'rows and',downloads,'embedded images',
          sha256(page_path.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build()
