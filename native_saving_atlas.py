"""Offline comparison of two QR savings questions at 160 starting grids."""
from collections import Counter
from hashlib import sha256
from json import dumps
from zipfile import ZipFile

from emit import BORDER
from native_frontier_atlas import entry
from native_grid_saving import DATA as GRID,FILES as PAIRS,records
from native_max_saving import DATA,FILES,OUT
from optimize import capacity

PAGE = OUT/'native-savings.html'


def rows():
    first,other = records(DATA),records(GRID,102)
    assert len(other)==102
    fields = ('example_cells','aligned_bits','optimized_bits','saving','ceiling')
    assets = []
    ids = {}
    def asset(b64):
        if b64 not in ids:
            ids[b64] = len(assets)
            assets.append(b64)
        return ids[b64]
    def read(z,e,v,row,col):
        key = row['example_key']
        n,x,y,g,h = (int(row[name]) for name in fields)
        u = int(row[col])
        assert x-y==g<=h and (g==h)==bool(int(row['exact']))
        r = dict(n=n,x=x,y=y,g=g,h=h,u=u)
        if g:
            assert key==f'{e}-{v}'
            data = entry(z,key,n,e,v,u,y)
            assert data['original']==x
            r.update({k:asset(data[k]) for k in ('aligned','best','input')})
        else:
            assert u==v and not key
        return r
    values = {}
    with ZipFile(FILES) as z,ZipFile(PAIRS) as grid:
        for (e,v),row in first.items():
            a = read(z,e,v,row,'optimized_version')
            b,status = None,'single'
            if (e,v) in other:
                line = other[e,v]
                b = read(grid,e,v,line,'minimum_version')
                status = line['comparison']
                assert b['u']<=a['u'] and b['g']<=a['g']
                assert (status=='tradeoff')==(b['h']<a['g'])
                assert (status=='equal')==(a['h']==b['g'] or
                            capacity(v,e)-b['g']<=capacity(b['u'],e))
            values[f'{e}-{v}'] = dict(a=a,b=b,status=status)
    assert Counter(r['status'] for r in values.values())==dict(equal=50,tradeoff=51,open=1,single=58)
    return values,assets


HTML = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QR savings by starting grid</title>
<style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui,sans-serif;color:#122e31;background:#f4f6f2;margin:0}
main{max-width:1000px;margin:auto;padding:3vw}h1{font:600 clamp(30px,4.2vw,51px)/1.1 Georgia,serif;margin:.25em 0}
label,small,footer{color:#456162;font-size:.9rem}p{margin:.5em 0}.tag{font-weight:700;font-size:.74rem;letter-spacing:.14em;color:#116d61}
.controls,nav,.downloads{display:flex;gap:12px;flex-wrap:wrap;align-items:end}
.controls{margin:24px 0 16px}nav{gap:6px;margin:4px 0 20px;align-items:center}
select,button,a{font:inherit;border:1px solid #9eb5b3;border-radius:6px;background:white;color:#143c3d;padding:7px 12px}
select{display:block;margin-top:4px;font-weight:600}button{cursor:pointer}button:hover,button[aria-pressed=true]{background:#104a47;color:white}
:focus-visible{outline:3px solid #d47e20;outline-offset:2px}
#status{padding:13px 18px;background:#d8eee2;border-left:4px solid #277357}
section{display:grid;gap:16px;grid-template-columns:1fr 1fr;margin-top:19px}article{min-width:0;background:white;border:1px solid #d7dfda;border-radius:10px;overflow:hidden;padding:18px}
h2{font-size:1.07rem;margin:0}strong{font:600 1.9rem/1.3 Georgia,serif;color:#106457}
.pair{display:grid;grid-template-columns:1fr 1fr;align-items:center;min-height:96px;gap:8px}
figure{margin:16px 0;text-align:center;min-width:0}img{width:100%;image-rendering:pixelated;display:block;margin:auto}
figcaption{font-size:.88rem}.downloads{gap:6px}.downloads a{font-size:.85rem;padding:5px 8px}
footer{margin:20px 0;max-width:85ch} [hidden]{display:none!important}
@media(max-width:740px){section{grid-template-columns:1fr}main{padding:18px}}
</style>
<main>
<div class="tag">QR MODEL 2 &nbsp; / &nbsp; 160 STARTS</div>
<h1>Which QR grid saves the most bits?</h1>
<p>Compare the largest bit saving with the saving possible on the smallest grid.
Each pair preserves its own text, bytes and correction level. The two examples may use different inputs.</p>
<div class="controls">
<label>Correction level<select id="level"><option>L</option><option>M</option><option>Q</option><option>H</option></select></label>
<label>Starting version<select id="version"></select></label>
</div>
<nav aria-label="Examples">Try
<button data-key="L-40">40-L · biggest saving</button>
<button data-key="M-36">36-M · tradeoff</button>
<button data-key="Q-21">21-Q · tie</button>
<button data-key="H-38">38-H · open</button></nav>
<div id="status" role="status"></div>
<section>@@CARDS@@</section>
<footer>Prices exclude terminator and padding. Areas exclude the quiet zone. A range starts at a verified saving and ends at a proved ceiling.
These constructed examples use explicit ECI and 13,977 eligible native cells.
Both zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0 recover the text. C++ also returns the exact bytes.
The tested Java readers replace the middle dot. Download either original PNG to scan it.</footer>
</main>
<script id="data" type="application/json">@@DATA@@</script>
<script>
const el=id=>document.getElementById(id),num=x=>x.toLocaleString('en-US');
const [rows,assets]=JSON.parse(el('data').textContent);
const levels=el('level'), versions=el('version'), buttons=document.querySelectorAll('button');
const side=v=>17+4*v;
function show(id,p,key,v,e){
 const get=k=>el(id+k);
 get('card').hidden=!p;
 if(!p)return;
 get('gain').textContent=num(p.g)+(p.g<p.h?'–'+num(p.h):'')+' bits';
 get('title').textContent=v+'-'+e+' → '+p.u+'-'+e+' · '+p.n+' characters';
 get('detail').textContent=num(p.x)+' → '+num(p.y)+' bits · '+(100*(1-(side(p.u)/side(v))**2)).toFixed(2)+'% less area';
 get('pair').hidden=get('links').hidden=!p.g;
 if(!p.g)return;
 for(const k of ['aligned','best','input']){
  const txt=k==='input', url='data:'+(txt?'text/plain;charset=utf-8':'image/png')+';base64,'+assets[p[k]];
  const link=get(k+'link');
  link.href=url;link.download=key+'-'+(id==='a'?'bits':'grid')+'-'+k+(txt?'.txt':'.png');
  if(txt)continue;
  const size=side(k==='aligned'?v:p.u);
  get(k).src=url;get(k).style.width=(100*(size+@@B@@)/(side(v)+@@B@@))+'%';
  get(k+'caption').textContent=size+' × '+size+' modules';
 }
}
function update(){
 const v=Number(versions.value),e=levels.value,key=e+'-'+v,row=rows[key];
 for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.key===key));
 const msg={open:'The two examples differ by four bits. Whether the best savings coincide is open.',
 equal:'The largest saving is attainable on the smallest grid.',
 tradeoff:'Reaching the smallest grid costs at least '+num(row.b?row.a.g-row.b.h:0)+' bits of potential savings.',
 single:row.a.g?'The bitstream can shrink. The grid must stay the same size.':'This start allows no bit or grid reduction.'};
 el('status').textContent=v+'-'+e+' · '+msg[row.status];
 show('a',row.a,key,v,e);show('b',row.b,key,v,e);
}
versions.replaceChildren(...Array.from({length:40},(_,i)=>new Option(String(i+1),String(i+1))));
versions.onchange=levels.onchange=update;
for(const b of buttons)b.onclick=()=>{[levels.value,versions.value]=b.dataset.key.split('-');update()};
buttons[0].onclick();
</script></html>
"""


def card(i,title):
    return f"""<article id="{i}card"><h2>{title}</h2><strong id="{i}gain"></strong>
<p id="{i}title"></p><small id="{i}detail"></small>
<div class="pair" id="{i}pair"><figure><img id="{i}aligned" alt="Aligned QR"><figcaption id="{i}alignedcaption"></figcaption></figure>
<figure><img id="{i}best" alt="Optimized QR"><figcaption id="{i}bestcaption"></figcaption></figure></div>
<div class="downloads" id="{i}links"><a id="{i}alignedlink">Aligned PNG</a><a id="{i}bestlink">Optimized PNG</a>
<a id="{i}inputlink">Text and bytes</a></div></article>"""


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    data = rows()
    cards = card('a','Maximize bit savings')+card('b','Use the smallest grid')
    html = HTML.replace('@@CARDS@@',cards).replace('@@B@@',str(2*BORDER))
    html = html.replace('@@DATA@@',dumps(data,separators=(',',':')))
    assert '@@' not in html
    PAGE.write_text(html,encoding='utf8')
    print('Starts',len(data[0]),'distinct assets',len(data[1]),'SHA256',sha256(PAGE.read_bytes()).hexdigest())


if __name__=='__main__':
    verify()
