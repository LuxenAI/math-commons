"""Build a self-contained comparison of attained grid, input length and bit cost."""
from csv import DictReader
from hashlib import sha256
from zipfile import ZipFile

from native_atlas import OUT,uri
from optimize import capacity

PAGE = OUT/'native-lengths.html'
DATA = OUT/'native-strict-length.csv'
COST = OUT/'native-strict-peak.csv'
ARCHIVES = (OUT/'native-strict-peak.zip',OUT/'native-strict-length.zip')

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f6f7f3;color:#143637;font:16px/1.5 system-ui,sans-serif;
font-variant-numeric:tabular-nums}main{max-width:1120px;margin:auto;padding:28px 24px}
header,article,.caption{display:flex;justify-content:space-between;gap:12px;align-items:center}
header{border-bottom:1px solid #c9d6ce;padding-bottom:12px}header strong,small{font-size:12px;
text-transform:uppercase;letter-spacing:.08em;font-weight:700}h1{font-size:clamp(27px,3vw,41px);
letter-spacing:-.035em;line-height:1.1;margin:21px 0 9px}p{margin:7px 0 16px;max-width:850px}
a{color:#006459;text-underline-offset:3px}a:focus-visible{outline:3px solid #eb8a35;outline-offset:2px}
.layout{display:grid;grid-template-columns:265px 1fr;gap:20px;align-items:start}
nav,figure{border:1px solid #d0dfd7;border-radius:14px;background:white;padding:15px}
nav{display:grid;gap:10px}h2,h3{font-size:17px;line-height:1.3;margin:0}
nav h3{font-size:13px;margin-bottom:6px}nav p{font-size:13px;margin:0;color:#506363}
.row{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}
label{border-radius:5px;position:relative;background:#e7efea;cursor:pointer;text-align:center;
font-weight:600;font-size:13px;padding:4px 0;color:#17413c}
input{opacity:0;position:absolute;inset:0;width:100%;height:100%;margin:0;cursor:pointer}
label:hover{background:#c9e8da}label:has(:checked){color:white;background:#106554}
label:has(:focus-visible){outline:3px solid #ed8938}
section{display:none}article{background:#133e3e;color:white;padding:15px 19px;border-radius:14px;
display:grid;grid-template-columns:1.25fr 1fr 1fr}article small{color:#a9d8c8;display:block}
article b{font-size:clamp(20px,2vw,28px);letter-spacing:-.02em;white-space:nowrap}
.pair,.images{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin:14px 0}
.images{gap:4px}figure{margin:0;min-width:0}.caption{font-size:14px}.caption b{font-size:21px}
img{display:block;width:100%;height:auto;image-rendering:pixelated}aside{color:#436361;
font-size:14px;padding:6px 0}figure a{font-size:14px}figure .images a{text-align:center;
font-size:13px}h2{padding-bottom:9px;border-bottom:1px solid #e3eae7}
.bar{height:6px;background:#e3eee9;border-radius:8px;margin:9px 0 11px;overflow:hidden}
.bar i{display:block;height:100%;background:#08836e}figure+figure .bar i{background:#5068a1}
footer{margin-top:16px;border-top:1px solid #c9d6ce;padding-top:11px;color:#496464;font-size:13px}
@media(max-width:955px){.layout{grid-template-columns:1fr}nav{grid-template-columns:repeat(4,1fr)}
nav p{grid-column:1/-1}label{padding:6px 0}.row{grid-template-columns:repeat(6,1fr)}}
@media(max-width:710px){main{padding:15px 12px}nav{grid-template-columns:repeat(2,1fr)}
.row{grid-template-columns:repeat(7,1fr)}.pair{grid-template-columns:1fr}
article{gap:8px;grid-template-columns:1.1fr 1fr 1fr;padding:11px}
article b{font-size:17px}article small{font-size:10px;letter-spacing:.02em}label{font-size:12px}
header strong{font-size:11px}header a{font-size:13px}}
"""


def sample(archive,key,kind,level,v,u,n,x,y):
    title = 'Fewest input characters' if kind=='short' else 'Fewest encoded bits'
    content = archive.read(key+'.txt')
    text,h = content.decode('utf8').splitlines()
    assert len(text)==n and len(bytes.fromhex(h))==2*n
    limit = capacity(u,level)
    images = []
    for label,k in [('aligned',v),('best',u)]:
        name = f'{key}-{label}.png'
        src = uri(archive.read(name),'image/png')
        images.append(f'<a href="{src}" download="{kind}-{name}"><img src="{src}" loading="lazy" '
                      f'alt="{title}, {label} QR {k}-{level}">{k}-{level} PNG</a>')
    return f"""<figure><h2>{title}</h2>
<div class="caption"><b>{n} characters</b> {2*n:,} raw bytes</div>
<div class="images">{''.join(images)}</div>
<div class="caption">Aligned<span>{x:,} bits</span></div>
<div class="caption">Optimized<b>{y:,} bits</b></div>
<div class="bar"><i style="width:{100*y/limit:.3f}%"></i></div>
<div class="caption">{limit-y:,} spare bits
<a download="{kind}-{key}.txt" href="{uri(content,'text/plain;charset=utf-8')}">Text and bytes</a></div></figure>"""


def verify(extended=False):
    if extended:
        page,data,cost = OUT/'native-open-lengths.html',OUT/'native-open-length.csv',OUT/'native-prices.csv'
        archives = OUT/'native-examples.zip',OUT/'native-open-length.zip'
    else:
        page,data,cost,archives = PAGE,DATA,COST,ARCHIVES
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with cost.open(encoding='ascii') as f:
        prices = {r['level']+'-'+r['aligned_version']:r for r in DictReader(f)}
    with data.open(encoding='ascii') as f:
        records = list(DictReader(f))
    controls,panels,style = [],[],[]
    with ZipFile(archives[0]) as low,ZipFile(archives[1]) as short:
        for e in 'LMQH':
            buttons = []
            for r in records:
                if r['level']!=e:
                    continue
                v,u,n,x,y,old,bits = [int(r[k]) for k in (
                    'aligned_version','minimum_version','minimum_cells','aligned_bits',
                    'minimum_bits_at_minimum_cells','earlier_cells','minimum_bits_any_length')]
                key = f'{e}-{v}'
                earlier = prices[key]
                a = int(earlier['aligned_bits'])
                assert (u,old,bits)==tuple(int(earlier[k]) for k in ('minimum_version','input_cells' if extended else 'cells','minimum_bits'))
                assert n<=old and bits<=y<=capacity(u,e)
                checked = ' checked' if key==('L-39' if extended else 'L-40') else ''
                buttons.append(f'<label><input type="radio" name="pick" id="{key}"{checked} '
                               f'aria-label="{v}-{e} to {u}-{e}, minimum {n} characters">{v}</label>')
                style.append(f'main:has(#{key}:checked) .p-{key}'+'{display:block}')
                first = sample(low,key,'bits',e,v,u,old,a,bits)
                second = sample(short,key,'short',e,v,u,n,x,y)
                detail = (f'The shorter input needs {y-bits} more bits and saves {2*(old-n)} raw bytes.'
                          if n<old else 'One input achieves both minima.')
                if extended:
                    detail += (' The length minimum holds at any reader lead.' if r['length_lead_cap']=='any'
                               else ' The length proof allows a lead of up to three characters.')
                panels.append(f"""<section class="p-{key}"><article>
<div><small>Versions</small><b>{v}-{e} → {u}-{e}</b></div>
<div><small>Fewer characters</small><b>{old-n}</b></div>
<div><small>Extra bits</small><b>{y-bits}</b></div></article>
<div class="pair">{first}{second}</div>
<aside>{detail} Both optimized grids measure {17+4*u} × {17+4*u} modules before the quiet zone.
Each pair preserves the text, raw bytes and level. The two inputs can differ.</aside></section>""")
            controls.append(f'<div><h3>Correction {e}</h3><div class="row">{"".join(buttons)}</div></div>')
    size = 102 if extended else 97
    assert len(panels)==size
    more = sum(int(r['minimum_bits_at_minimum_cells'])>int(r['minimum_bits_any_length']) for r in records)
    label = 'Full native comparison' if extended else 'Strict comparison'
    alphabet = ('13,977 eligible two-byte Kanji and Hanzi cells, including the middle dot' if extended else
                '13,976 eligible two-byte Kanji and Hanzi cells, excluding the middle dot')
    lead = 'three' if extended else 'two'
    caution = 'The Java controls replace the middle dot with U+30FB. ' if extended else ''

    doc = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>QR input length and bit cost</title><style>{STYLE}{''.join(style)}</style>
<main><header><strong>QR Model 2 · {label}</strong>
<a download="{data.name}" href="{uri(data.read_bytes(),'text/csv')}">Download {size} rows</a></header>
<h1>How short can the input be?</h1>
<p>Each starting version has a smallest reachable grid. In {more} of {size} cases,
the shortest input that reaches it costs more bits. Choose a starting version to compare the two minima.</p>
<div class="layout"><nav>{''.join(controls)}<p>Only starts that allow a smaller grid appear here.</p></nav>
<div>{''.join(panels)}</div></div>
<footer>These constructed examples use {alphabet}.
Both encodings declare character sets. The aligned plan requires agreement at each character.
The alternative allows zxing-cpp to complete up to {lead} characters ahead of JavaScript before final agreement.
{caution}Bits exclude padding. Select any QR image to save the original PNG.</footer></main></html>"""
    page.write_text(doc,encoding='utf8')
    print('Paired comparisons',len(panels),'images',doc.count('<img '),
          'downloads',doc.count('download='),sha256(page.read_bytes()).hexdigest())


if __name__=='__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--extended',action='store_true',help='Include the middle dot')
    verify(**vars(parser.parse_args()))
