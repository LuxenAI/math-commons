"""An offline explorer of length limits and QR bit prices at lead three."""
from base64 import b64encode
from csv import DictReader
from hashlib import sha256
from json import dumps
from struct import unpack
from zipfile import ZipFile

from emit import BORDER, BOX, stream
from native_atlas import OUT
from native_frontier_counts import BOUNDS
from optimize import capacity

DATA = OUT/'native-frontier.csv'
FILES = OUT/'native-frontier.zip'
PAGE = OUT/'native-frontier.html'


def encoded(content):
    return b64encode(content).decode('ascii')


def entry(archive,key,n,e,v,u,bits):
    source = archive.read(key+'.txt')
    text,h = source.decode('utf8').splitlines()
    raw = bytes.fromhex(h)
    assert len(text)==n and len(raw)==2*n
    record = dict(n=n,bits=bits,input=encoded(source))
    for label,k in (('aligned',v),('best',u)):
        name = key+'-'+label
        segments = [(int(a),int(m),bytes.fromhex(w)) for a,m,w in
                    (s.split() for s in archive.read(name+'.segments').decode('ascii').splitlines())]
        assert b''.join(w for _,_,w in segments)==raw
        price = len(stream(k,segments))
        assert capacity(k-1,e)<price<=capacity(k,e)
        if label=='aligned':
            record['original'] = price
        else:
            assert price==bits
        png = archive.read(name+'.png')
        assert png.startswith(b'\x89PNG\r\n\x1a\n')
        side = BOX*(17+4*k+2*BORDER)
        assert unpack('>II',png[16:24])==(side,side)
        record[label] = encoded(png)
    return record


def collect():
    cases = {}
    with BOUNDS.open(encoding='ascii') as src:
        limits = {(r['level'],int(r['aligned_version']),int(r['cell_limit'] or 0)):
                  (int(r['lower_bound']),int(r['attained'])) for r in DictReader(src)}
    assert len(limits)==845
    with DATA.open(encoding='ascii') as f, ZipFile(FILES) as archive:
        for row in DictReader(f):
            e = row['level']
            v,u,first,last = (int(row[k]) for k in
                               ('aligned_version','minimum_version','minimum_cells','last_cells'))
            key = f'{e}-{v}'
            prices = list(map(int,row['prices_by_limit'].split()))
            assert key not in cases and 10<=u<v<=40
            assert prices==sorted(prices,reverse=True) and len(prices)==last-first+1
            length,known = limits.pop((e,v,0))
            assert length<=known==first
            lower = []
            points = []
            for i,bits in enumerate(prices):
                floor,hi = limits.pop((e,v,first+i))
                assert floor<=hi==bits
                lower.append(floor)
                if not i or bits<prices[i-1]:
                    n = first+i
                    points.append(entry(archive,f'{key}-{n}',n,e,v,u,bits))
            assert points[-1]['bits']==prices[-1]
            cases[key] = dict(e=e,v=v,u=u,limit=capacity(u,e),prices=prices,points=points,lower=lower,length=length)
        total = sum(len(r['points']) for r in cases.values())
        assert len(archive.namelist())==5*total
    assert (len(cases),total,sum(len(r['prices']) for r in cases.values()))==(102,659,743)
    assert not limits
    assert sum(row['length']==row['points'][0]['n'] for row in cases.values())==63
    assert sum(lo==hi for row in cases.values() for lo,hi in zip(row['lower'],row['prices']))==641
    return cases


HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QR lab · Characters and bits</title>
<style>
:root{--ink:#16322e;--muted:#506761;--stroke:#d7e1db;--green:#056554;--wash:#e5f3ed;--lime:#c8f49a;--orange:#ab490e}
*{box-sizing:border-box}body{margin:0;background:#f5f6f0;color:var(--ink);font:16px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1140px;margin:auto;padding:23px 28px 36px}header,.line,.buttons,.logo{display:flex;align-items:center;justify-content:space-between;gap:10px}
header{padding-bottom:16px;border-bottom:1px solid #cbd8cd}.logo{font-size:14px;font-weight:700}
.logo svg{width:25px;fill:var(--green)}h1,h2,p,figure{margin:0}h1{font-size:clamp(30px,4vw,46px);letter-spacing:-.055em;line-height:1.1;margin:23px 0 8px}
h2{font-size:19px;letter-spacing:-.03em}p{color:var(--muted)}.lede{max-width:860px}
a,button{color:var(--green)}a{text-underline-offset:3px}button,select,input{cursor:pointer;font:inherit}
button,select,.download{font-size:14px;font-weight:650;padding:8px 13px;border:1px solid var(--stroke);border-radius:9px;background:white}
.download{text-decoration:none}button:hover,select:hover,a.download:hover{border-color:var(--green);background:var(--wash)}
button[aria-pressed=true]{background:var(--green);color:white;border-color:var(--green)}:focus-visible{outline:3px solid #de792d;outline-offset:3px}
.layout{display:grid;grid-template-columns:minmax(0,1.12fr) minmax(0,1fr);gap:16px;margin:22px 0 15px}
.panel{background:#fff;border:1px solid var(--stroke);border-radius:18px;overflow:hidden;padding:22px;min-width:0}
.buttons{gap:5px;justify-content:start}.controls{display:flex;gap:17px;justify-content:space-between;align-items:end;flex-wrap:wrap;padding-bottom:18px;border-bottom:1px solid var(--stroke)}
select{min-width:125px;color:var(--ink)}.eyebrow,.small{font-size:12px;letter-spacing:.065em;font-weight:670;text-transform:uppercase}
.eyebrow{color:var(--muted);display:block;margin-bottom:6px}.summary{margin:17px 0 0;align-items:start}
strong{font-weight:680}output{font-weight:700;letter-spacing:-.045em;font-size:clamp(23px,3vw,31px);line-height:1}
.right{text-align:right}#chart{width:100%;display:block;height:192px;cursor:pointer;touch-action:pan-y}
#chart text{font:12px system-ui,sans-serif;fill:var(--muted);font-variant-numeric:tabular-nums}
#chart text.current{font-weight:750;fill:var(--green)}
#range{accent-color:var(--green);display:block;width:100%;height:21px;margin:4px 0 9px}
#hint{font-size:14px;margin-top:15px;min-height:42px}#result{background:var(--ink);color:white;border-color:var(--ink);display:flex;flex-direction:column}
#result .eyebrow,#result p{color:#c0d5cf}#result output{color:var(--lime)}#move{font-size:clamp(21px,2.8vw,30px);letter-spacing:-.04em}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin:17px 0}.pair figure{min-width:0}
.image{display:grid;place-items:center;aspect-ratio:1;background:white;border-radius:10px}
img{display:block;image-rendering:pixelated;max-width:100%;height:auto}.pair a{color:var(--lime);font-size:13px}
figcaption{font-size:13px;line-height:1.7;margin-top:9px}figcaption strong{display:block;font-size:16px}
#result .bottom{border-top:1px solid #47635e;padding-top:14px;margin-top:auto}#result .bottom a{color:var(--lime);font-size:14px}
#scope{border-top:1px solid var(--stroke);padding-top:10px;font-size:14px;color:var(--green)}#result p{font-size:14px}#gridNote{margin-top:5px}details{font-size:14px;padding:12px 3px;border-bottom:1px solid var(--stroke)}
summary{cursor:pointer;font-weight:660}details p{margin:10px 0 3px;max-width:900px}table{border-collapse:collapse;width:100%;margin:10px 0}
td,th{text-align:right;border-bottom:1px solid var(--stroke);padding:7px}th:first-child,td:first-child{text-align:left}tr.active{background:var(--wash)}
footer{font-size:13px;color:var(--muted);margin-top:14px}
@media(max-width:850px){main{padding:15px;max-width:650px}.layout{grid-template-columns:1fr}.panel{padding:18px}.image{max-width:240px}}
@media(max-width:465px){main{padding:12px}.panel{padding:14px}.logo{font-size:12px;gap:5px}.logo svg{width:19px}
.controls{gap:9px}.eyebrow{font-size:10.5px}button,select,.download{font-size:13px;padding:7px 10px}select{min-width:95px}
.lede,body{font-size:14px}#chart{height:165px}figcaption strong{font-size:14px}.pair{gap:9px}
#result .line{flex-wrap:wrap}.layout{margin:15px 0}#result p{font-size:13px}td,th{padding:6px 3px;font-size:12px}}
</style></head><body><main>
<header><div class="logo"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="M0 0h10v10H0zM3 3v4h4V3zM14 0h10v10H14zM17 3v4h4V3zM0 14h10v10H0zM3 17v4h4v-4zM14 14h4v4h-4zM20 14h4v10H14v-4h6z"/></svg>QR lab · Model 2</div>
<a class="download" download="native-frontier.csv" href="data:text/csv;base64,CSV_DATA">Download CSV ↓</a></header>
<h1>Fewer characters or fewer bits?</h1>
<p class="lede">Choose a starting QR and set a character limit. The chart shows the lowest bit count for the smallest grid when one reader can finish up to three characters ahead.</p>
<noscript>Open this file in a browser with JavaScript enabled to explore the embedded examples.</noscript>
<div class="layout">
<section class="panel" aria-label="Character limits and prices">
<div class="controls"><div><span class="eyebrow" id="levelLabel">Error correction</span>
<div class="buttons" id="levels" role="group" aria-labelledby="levelLabel"><button>L</button><button>M</button><button>Q</button><button>H</button></div></div>
<label><span class="eyebrow">Starting version</span><select id="version"></select></label></div>
<div class="line summary" aria-live="polite"><div><label class="eyebrow" for="range">Character limit</label><output id="budget"></output></div>
<div class="right"><span class="eyebrow">Minimum bits</span><output id="price"></output></div></div>
<svg id="chart" role="img" aria-label="Minimum bits by allowed characters. Tap a point or use the slider."></svg>
<input type="range" id="range" min="0" step="1">
<div class="line"><button id="first">Shortest input</button><button id="last">Fewest bits</button></div>
<p id="hint"></p><p id="scope" aria-live="polite"></p></section>
<section class="panel" id="result" aria-label="Selected QR pair">
<div class="line"><div><span class="eyebrow">Versions</span><h2 id="move"></h2></div>
<div class="right"><span class="eyebrow">Less grid area</span><output id="area"></output></div></div>
<div class="pair"><figure><a class="image" id="left"><img id="a" alt="Aligned QR"></a>
<figcaption>Aligned<strong id="aBits"></strong><span id="aSize"></span> · <a id="aPNG">PNG ↓</a></figcaption></figure>
<figure><a class="image" id="right"><img id="b" alt="Optimized QR"></a>
<figcaption>Optimized<strong id="bBits"></strong><span id="bSize"></span> · <a id="bPNG">PNG ↓</a></figcaption></figure></div>
<div class="bottom"><div class="line"><strong id="actual"></strong><a id="input">Text and bytes ↓</a></div><p id="gridNote"></p></div>
</section></div>
<details><summary>All limits for this QR</summary><table><thead><tr><th>Allowed</th><th>Used</th><th>Bits</th><th>Lower bound</th><th>Spare</th></tr></thead><tbody id="rows"></tbody></table></details>
<details><summary>What the comparison measures</summary>
<p>The 102 starting cases cover all reductions in this declared QR Model 2 comparison. Inputs use 13,977 shared native Kanji and Hanzi cells, each with one Unicode character and two prescribed bytes. Both plans explicitly declare their character sets. Grid area excludes the quiet zone.</p>
<p>Within each pair, the text, raw C++ bytes and error correction level stay fixed. Different points may use different inputs. The aligned readers agree at every cell. In the optimized plan C++ can finish up to three characters ahead of JavaScript, and the final text agrees.</p>
<p>The pinned readers are zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0. Both Java controls replace · (U+00B7) with ・ (U+30FB). These synthetic examples depend on reader behavior.</p></details>
<p>Lower bounds allow unlimited reader lead. The upper value comes from the example shown. For 641 of the 743 character limits the two agree. <a download="native-frontier-bounds.csv" href="data:text/csv;base64,BOUND_DATA">Download the proof intervals ↓</a></p>
<footer>102 starting cases · 743 character limits · 659 distinct choices · 63 shortest lengths proved at any lead</footer>
</main>
<script type="application/json" id="data">JSON_DATA</script>
<script>
'use strict';
const get=id=>document.getElementById(id), put=(id,s)=>get(id).textContent=s;
const data=JSON.parse(get('data').textContent), fmt=n=>n.toLocaleString('en-US');
const range=get('range'),version=get('version'),chart=get('chart');
const buttons=Array.from(get('levels').children);
const bits=n=>fmt(n)+(n===1?' bit':' bits');
let row,index,scale;
function choose(e,v){
  const versions=Object.values(data).filter(r=>r.e===e).map(r=>r.v).sort((a,b)=>a-b);
  v=Math.max(v,versions[0]);
  version.replaceChildren(...versions.map(n=>new Option('Version '+n,n)));
  version.value=v;
  buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.textContent===e)));
  row=data[e+'-'+v];
  const first=row.points[0].n,end=first+row.prices.length-1;
  range.min=first;range.max=end;
  range.disabled=get('first').disabled=get('last').disabled=first===end;
  put('move',v+'-'+e+' → '+row.u+'-'+e);
  put('area',(100*(1-((17+4*row.u)/(17+4*v))**2)).toFixed(2)+'%');
  select(first);
}
function point(n){return row.points.filter(p=>p.n<=n).at(-1)}
function image(p,kind,id,link,size){
  const code=kind==='aligned'?'a':'b',pic=get(code);
  pic.src='data:image/png;base64,'+p[kind];
  pic.style.width=(100*(size+8)/(25+4*row.v))+'%';
  pic.alt=kind+' QR, version '+(size-17)/4+'-'+row.e;
  put(code+'Size',size+' × '+size);
  for(const a of [get(id),get(link)]){
    a.download=[row.e,row.v,p.n,kind].join('-')+'.png';a.href=pic.src;
  }
}
function select(n){
  const p=point(n),earliest=row.points[0],last=row.points.at(-1);
  index=n-earliest.n;range.value=n;
  range.setAttribute('aria-valuetext',n+' characters, '+bits(p.bits));
  put('budget',n);put('price',fmt(p.bits));put('actual',p.n+' characters · '+fmt(2*p.n)+' bytes');
  put('aBits',fmt(p.original)+' bits');put('bBits',fmt(p.bits)+' bits');
  put('gridNote',bits(p.original-p.bits)+' saved within this pair. '+bits(row.limit-p.bits)+' to spare in the smaller grid.');
  let hint='One input achieves both minima.';
  if(earliest!==last){
    if(p.n<n)hint='The '+p.n+'-character input still wins. Allowing '+n+' characters saves no extra bits.';
    else if(!index)hint='The lowest price takes '+(last.n-n)+' extra character'+(last.n-n===1?'':'s')+' and saves '+bits(p.bits-last.bits)+' on this same grid.';
    else hint='Compared with the shortest input, this saves '+bits(earliest.bits-p.bits)+' and uses '+(p.n-earliest.n)+' extra character'+(p.n-earliest.n===1?'':'s')+'.';
  }
  put('hint',hint);
  const lower=row.lower[index],priceProof=lower===p.bits?'The bit count is exact at any reader lead.':
    'With unlimited lead, the minimum is between '+fmt(lower)+' and '+bits(p.bits)+'.';
  const lengthProof=row.length===earliest.n?'The shortest length is also proved at '+earliest.n+'.':
    'The shortest length at unlimited lead lies between '+row.length+' and '+earliest.n+'.';
  put('scope',priceProof+' '+lengthProof);
  get('first').setAttribute('aria-pressed',String(n===earliest.n));
  get('last').setAttribute('aria-pressed',String(p===last));
  image(p,'aligned','left','aPNG',17+4*row.v);
  image(p,'best','right','bPNG',17+4*row.u);
  get('input').download=[row.e,row.v,p.n].join('-')+'.txt';
  get('input').href='data:text/plain;charset=utf-8;base64,'+p.input;
  get('rows').innerHTML=row.prices.map((bits,i)=>{
    const cap=earliest.n+i;
    return '<tr class="'+(cap===n?'active':'')+'"><td>'+cap+'</td><td>'+point(cap).n+'</td><td>'+fmt(bits)+'</td><td>'+fmt(row.lower[i])+'</td><td>'+fmt(row.limit-bits)+'</td></tr>';
  }).join('');
  draw();
}
function draw(){
  const w=chart.clientWidth,h=chart.clientHeight,x0=58,x1=w-17,top=24,base=h-25;
  const p=row.prices,count=p.length,first=row.points[0].n,span=p[0]-p.at(-1);
  const x=i=>count===1?(x0+x1)/2:x0+(x1-x0)*i/(count-1);
  const y=b=>span?top+(base-top)*(p[0]-b)/span:(top+base)/2;
  scale=clientX=>count===1?0:Math.min(count-1,Math.max(0,Math.round((count-1)*(clientX-chart.getBoundingClientRect().left-x0)/(x1-x0))));
  const path=p.map((b,i)=>i?'H'+x(i)+' V'+y(b):'M'+x(i)+' '+y(b)).join(' ');
  let svg='';
  const ticks=Array.from(new Set([p[0],Math.round((p[0]+p.at(-1))/2),p.at(-1)]));
  for(const b of ticks){
    svg+='<path d="M'+x0+' '+y(b)+'H'+x1+'" stroke="#d8e4df" stroke-dasharray="3 4"/>';
    svg+='<text x="0" y="'+(y(b)+4)+'">'+fmt(b)+'</text>';
  }
  if(span)svg+='<path d="'+path+' V'+base+' H'+x0+' Z" fill="#e5f3ed"/>';
  svg+='<path d="'+path+'" fill="none" stroke="#056554" stroke-width="2.6" stroke-linejoin="round"/>';
  svg+='<path d="M'+x(index)+' '+y(p[index])+'V'+base+'" stroke="#056554" stroke-dasharray="3 3"/>';
  for(let i=0;i<count;i++){
    if(!i||i===count-1||i===index||(x(1)-x(0)>36)){
      if(i===index||Math.abs(x(i)-x(index))>25)
        svg+='<text class="'+(i===index?'current':'')+'" text-anchor="middle" x="'+x(i)+'" y="'+(base+20)+'">'+(first+i)+'</text>';
    }
    const selected=i===index;
    svg+='<circle cx="'+x(i)+'" cy="'+y(p[i])+'" r="'+(selected?6.5:3.6)+'" fill="'+(selected?'#ab490e':'white')+'" stroke="'+(selected?'white':'#056554')+'" stroke-width="2"><title>'+ (first+i)+' characters · '+fmt(p[i])+' bits</title></circle>';
  }
  chart.innerHTML=svg;
}
buttons.forEach(b=>b.onclick=()=>choose(b.textContent,row.v));
version.onchange=()=>choose(row.e,Number(version.value));
range.oninput=()=>select(Number(range.value));
get('first').onclick=()=>select(row.points[0].n);
get('last').onclick=()=>select(row.points.at(-1).n);
chart.onclick=event=>select(row.points[0].n+scale(event.clientX));
window.addEventListener('resize',draw);
choose('L',39);
</script></body></html>"""


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cases = collect()
    page = HTML.replace('CSV_DATA',encoded(DATA.read_bytes())).replace(
        'BOUND_DATA',encoded(BOUNDS.read_bytes())).replace(
        'JSON_DATA',dumps(cases,sort_keys=True,separators=(',',':')))
    PAGE.write_text(page,encoding='utf8')
    print('Frontiers',len(cases),'limits',743,'choices',659,'images',1318,
          'downloads',1979,sha256(PAGE.read_bytes()).hexdigest())


if __name__=='__main__':
    verify()
