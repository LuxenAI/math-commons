"""Build a self-contained comparison of 36 verified version reductions."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from core_double import upgrade
from core_triple_fill import LEVELS, OUT
from emit import BORDER, BOX, stream, verify
from optimize import capacity


PAGE = OUT.parent/'qr-comparison.html'
HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QR Model 2 · Nine bits for one version</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f5ee;color:#172b24;font:16px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:auto;padding:clamp(14px,4vw,44px)}
header small,.k{font:600 12px/1.6 ui-monospace,monospace;letter-spacing:.1em;text-transform:uppercase;color:#126346}
h1{font-size:clamp(31px,5vw,52px);line-height:1.08;letter-spacing:-.04em;margin:.25em 0}
p{max-width:77ch;margin:8px 0 18px}form,.cards,.summary{display:flex;gap:16px;flex-wrap:wrap}
fieldset{padding:0;border:0;margin:0 18px 0 0}legend{padding:0 0 6px;font-weight:650;font-size:14px}
label{display:inline-block;margin:0 3px 4px 0;cursor:pointer}
label span{display:grid;place-items:center;background:#fff;border:1px solid #b8c8bd;border-radius:7px;width:clamp(29px,5vw,41px);height:38px;font-variant-numeric:tabular-nums}
input{position:absolute;opacity:0;width:1px;height:1px}
input:checked+span{background:#125c46;color:white;border-color:#125c46}
input:focus-visible+span{outline:3px solid #e08c31;outline-offset:2px}
article{display:none}article.H0{display:block}
.summary{margin:18px 0 14px;align-items:baseline;justify-content:space-between;gap:4px;color:#125c46}
.summary b{font-size:24px;letter-spacing:-.03em}
figure{margin:0;border-radius:16px;background:white;text-align:center;flex:1 1 285px;padding:16px 8px 18px;border:1px solid #d9e0d7}
figure+figure{border:2px solid #288066;padding:15px 7px 17px}
.frame{display:grid;place-items:center;width:min(100%,303px);aspect-ratio:1;margin:auto}
img{display:block;height:auto;image-rendering:pixelated}
figcaption b{display:block;font-size:21px}figcaption,details,footer{font-size:14px}
details{padding:16px 0;border-bottom:1px solid #cad6ca}summary{cursor:pointer;font-weight:600}
code{display:block;overflow-wrap:anywhere;margin:5px 0 12px}
footer{margin-top:18px;color:#44564c}a{color:#125c46}
@supports selector(main:has(input:checked)){article.H0{display:none}
"""


def buttons(name,legend,options,initial):
    fields = ''.join(f'<label><input type="radio" id="{name}{x}" name="{name}"'
                     f' value="{x}"{" checked" if x==initial else ""}><span>{x}</span></label>'
                     for x in options)
    return f'<fieldset><legend>{legend}</legend>{fields}</fieldset>'


def entry(level,v,slack):
    stem = f'{level}-{slack}'
    text,h = (OUT/f'{stem}.txt').read_text(encoding='utf8').splitlines()
    raw = bytes.fromhex(h)
    assert len(text)==84 and len(raw)==168
    cap = capacity(v,level)
    figures = []
    plans = []
    for kind,version,d in [('byte',v+1,cap-slack+9),('kanji',v,cap-slack)]:
        path = OUT/f'{stem}-{kind}'
        rows = path.with_suffix('.segments').read_text().splitlines()
        segs = [(int(a),int(m),bytes.fromhex(w)) for a,m,w in (r.split() for r in rows)]
        assert b''.join(w for a,m,w in segs)==raw
        assert len(stream(version,segs))==d<=capacity(version,level)
        plans.append(segs)
        png = path.with_suffix('.png').read_bytes()
        verify(png,text,raw,level,version)
        side = 17+4*version
        width = (side+2*BORDER)*BOX//2
        assert width<=303
        url = 'data:image/png;base64,'+b64encode(png).decode()
        caption = f'{version}-{level} · {side} × {side}'
        figures.append(f'<figure><span class="k">∥ in {kind.title()} mode</span>'
                       f'<div class="frame"><img src="{url}" style="width:{100*width/303:.6f}%" '
                       f'alt="QR version {version} at {level}"></div>'
                       f'<figcaption><b>{caption}</b>{d:,} bits · '
                       f'<a href="{url}" download="{path.name}.png">Save PNG</a></figcaption></figure>')
    assert upgrade(plans[0])==plans[1]
    side = 17+4*v
    saving = 100*(1-(side/(side+4))**2)
    label = f'{v}-{level}'
    rows = ''.join(figures)
    return text,f"""<article class="{level}{slack}">
<div class="summary"><b>{saving:.2f}% less grid area</b>
<span>{cap-slack:,} of {cap:,} bits in {label}</span></div>
<div class="cards">{rows}</div>
<details><summary>Identical text and raw bytes in both images</summary>
<p>84 Unicode scalars and 168 bytes. SHA-256 of the shared byte string</p>
<code>{sha256(raw).hexdigest()}</code>Text<code>{escape(text)}</code>
Raw bytes in hexadecimal<code>{h}</code></details></article>"""


def build():
    rules,items,texts = [],[],set()
    for level,v in LEVELS.items():
        for slack in range(9):
            rules.append(f'main:has(#ec{level}:checked):has(#s{slack}:checked) .{level}{slack}'
                         '{display:block}')
            t,item = entry(level,v,slack)
            items.append(item)
            texts.add(t)
    assert len(texts)==1 and len(items)==36
    PAGE.write_text(HEAD+'\n'.join(rules)+"""
}</style></head><body><main>
<header><small>QR Model 2 &nbsp; / &nbsp; 36 verified comparisons</small>
<h1>Nine bits save one QR version</h1>
<p>One symbol changes how it encodes ∥. Both images preserve the same 84 characters,
168 bytes and correction level. Changing the controls selects a different test case.</p></header>
<form>"""+buttons('ec','Error correction','LMQH','H')+
        buttons('s','Unused data bits in the smaller QR',range(9),0)+'</form>'+
        '\n'.join(items)+"""
<footer>Grid sizes exclude the white quiet zone. Both images passed zxing-cpp 2.3.0
in Plain mode and @zxing/library 0.23.0 on Node 24.22.3. C++ also verified every byte.
Java ZXing 2.3.0 and 3.5.3 decoded ‖ instead of ∥. These synthetic samples
test a specific reader pair. Open the saved page in a modern browser to change examples.</footer>
</main></body></html>""",encoding='utf8')
    print('Verified 36 pairs of images and streams',sha256(PAGE.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build()
