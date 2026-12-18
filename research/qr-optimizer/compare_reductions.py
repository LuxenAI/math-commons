"""Create an offline viewer of the fixed-input grid reductions."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from core_triple_gallery import HEAD
from emit import BORDER, verify
from optimize import capacity


OUT = Path(__file__).resolve().parent/'out'
PAGE = OUT/'qr-reductions.html'


def cases():
    from native_short import FIRST, LONG
    for key,items in [('loop',LONG),('first',FIRST)]:
        for e,n,v,u,x,y in items:
            text = (f'This is the shortest version saving at {e} with a lead of up to four characters. '
                    f'It uses {n} cells.' if key=='first' else
                    f'{n} repeats of a twelve-character loop give the largest area saving at {e} '
                    'for a lead of up to four characters with explicit declarations.')
            if e=='L' and key=='loop':
                text += ' At L the grid saving is optimal even without a lead cap.'
            yield (f'native-short/{e}-{key}','','-aligned','-best',v,u,e,x,y,
                   text+' Both Java builds change · to ・ in both images.')
    from native_middle import RENDER as MIDDLE
    for (v,e,exact),(u,x,y) in MIDDLE.items():
        note = (f'All aligned {v}-{e} inputs need at least {y:,} bits with a lead of up to '
                'three characters. Both Java builds change · to ・.')
        yield (f'native-middle/{e}-{v}','','-aligned','-best',v,u,e,x,y,note)
    from native_cut import RENDER as CUT
    for (v,e,exact),(u,x,y) in CUT.items():
        note = (f'Among aligned {v}-{e} inputs this reaches the least bit count with a lead '
                'of up to three characters. ')
        if v==40:
            note += 'The version minimum holds at any lead. '
        yield (f'native-cut/{e}-{v}','','-aligned','-best',v,u,e,x,y,
               note+'Both Java builds change · to ・.')
    from native_residue import RENDER
    for (v,e,exact),(u,x,y) in RENDER.items():
        tag = f'{e}-{v}'+('-one' if exact else '')
        note = ('Here the aligned plan exceeds 39-L by exactly one bit. ' if exact else
                'This example reaches the minimum bit count on the 3,450-state graph. ')
        if v==40:
            note += 'Version 26-L is optimal even with unrestricted reader lead. '
        yield (f'native-residue/{tag}','','-aligned','-best',v,u,e,x,y,
               note+'Both Java builds change · to ・.')
    for v,u,x,y in [(39,25,21617,10145),(40,26,22497,10651)]:
        yield (f'native-boundary/L-{v}','','-aligned','-best',v,u,'L',x,y,
               f'The aligned price is exactly one bit over {v-1}-L capacity. '
               'The smaller plan reaches a lead of three. Both Java builds change · to ・.')
    yield ('native-five/','input','aligned','best',40,29,'L',22514,13006,
           'On this 566-cell input the smaller plan reaches a lead of five during its exit. '
           'The two pinned readers recover the exact text. Both Java builds change · to ・.')
    yield ('native-five-middle/','input','aligned','best',37,26,'L',19488,10908,
           'Shorter count fields at version 26 save 304 bits. The exit reaches five. '
           'Both Java builds change · to ・.')
    yield ('native-odd/','input','aligned','best',40,32,'L',22545,15553,
           'An 18-cell period attains the best cyclic ratio at a fixed lead of three. '
           'The exit reaches four. Both Java builds change · to ・.')
    for k,v,u,x,y in [(18,40,36,22499,19335),(78,39,38,21984,21132)]:
        yield (f'native-period/{k}','','-aligned','-best',v,u,'L',x,y,
               f'The {k}-cell repeat keeps the C++ reader three characters ahead. '
               'All eight builds recover the same text from both images.')

    yield ('native-tuned/','input','aligned','best',40,35,'L',22502,18262,
           'A four-character lead saves five versions on 570 cells. The aligned plan exceeds '
           '39-L by six bits. All eight builds agree on the text.')
    yield ('native-tuned-short/','input','aligned','best',30,26,'L',13282,10830,
           'Changing the end of the same 36-cell cycle lets the smaller image use shorter '
           'count fields. All eight builds agree on the text.')
    yield ('native-even/','input','aligned','best',40,39,'L',22547,22283,
           'Nine repeats of a 36-cell loop keep the C++ reader four characters ahead. '
           'Both images passed all eight reader builds.')
    for e,v,u,a,b in [('L',39,25,21722,10154),('M',38,25,16322,7994),
                      ('Q',39,27,12028,6464),('H',40,29,9842,5558)]:
        note = ('The readers can finish up to three characters apart before they agree again. '
                'That reduces twelve assignment changes to two per repeat. Both Java ZXing builds '
                'read · as ・ in both images. The two pinned readers recover the exact text.')
        yield f'native-dot/{e}','-input','-aligned','-best',v,u,e,a,b,note
    for key,v,u,a,b in [('L-area',28,24,11756,9380),('L-drop',40,35,22506,18438),
                        ('M-area',29,25,9679,7831),('Q-area',36,32,10367,8819),
                        ('H-area',38,34,8779,7591),('L-fill',30,26,13880,10960)]:
        note = {'L-drop':'Five versions is the largest possible drop at L.',
                'L-fill':'Both symbols fill their bit capacity exactly.'}.get(
                    key,'This is the maximum area saving at this correction level.')
        yield (f'native-peak/{key}','','-aligned','-best',v,u,key[0],a,b,
               'Both images require declarations. C++ may finish up to two characters ahead of JS. '
               +note+' The proof covers mixed native cells. All eight reader builds agree.')
    yield ('native-limit/M-85','','-aligned','-best',15,14,'M',2927,2911,
           'At 85 native cells this is the shortest version saving with declarations and a lead of at most two. '
           'The 14-M capacity is 2,920 bits. All eight reader builds agree.')

    for key,v,u,a,b in [('L-52',37,33,19511,16543),('L-61',40,36,22607,18991),
                        ('M-22',28,25,9191,7927),('M-47',40,36,17791,15183),
                        ('Q-27',37,34,10911,9743),('H-22',39,36,9191,8383)]:
        note = ('Both plans require explicit declarations. Letting C++ read ahead and catch up with JS '
                'allows two character-set switches per eight-character cycle instead of eight. '
                'All eight reader builds agree on both images.')
        yield f'native-cycle/{key}','','-aligned','-best',v,u,key[0],a,b,note

    for key,e,v,u,a,b,description in [
        ('L-261','L',28,13,11745,3411,'261 characters alternating · and 汉. The declared plan misses 27-L by one bit.'),
        ('name','H',3,1,135,68,'达·芬奇 fits 1-H with four bits to spare.'),
        ('city','Q',2,1,149,81,'中国·北京 fits in one automatic Hanzi segment.'),
        ('M-201','M',28,13,9045,2631,'201 characters alternating · and 汉.'),
        ('Q-144','Q',28,13,6480,1890,'144 characters alternating · and 汉.'),
        ('H-204','H',39,19,9180,2670,'204 characters alternating · and 汉.'),
        ('L-500','L',40,20,22500,6518,'500 characters alternating · and 汉.'),
        ('M-394','M',40,20,17730,5140,'394 characters alternating · and 汉.'),
        ('Q-282','Q',40,20,12690,3684,'282 characters alternating · and 汉.'),
        ('H-218','H',40,20,9810,2852,'218 characters alternating · and 汉.')]:
        note = ' Explicit declarations force switches that automatic mode avoids. Both Java readers change the middle dot in both images.'
        yield f'hanzi/{key}','','-old','-new',v,u,e,a,b,description+note
    yield 'hanzi/wish','','-old','-new',2,1,'H',80,68,'一路平安 keeps the same eight bytes. Removing a single declaration saves one version. Both images passed all eight reader builds.'
    for key,v,u,a,b in [('Q-10',5,3,385,270),('L-325',31,24,13913,9391),('M-237',30,23,10193,6875),
                        ('H-142',31,24,6078,4104),('Q-302',40,33,12986,9362)]:
        note = 'Five repetitions of 漢汉 miss 4-Q by one bit with explicit declarations.' if key=='Q-10' else 'The two forms 漢 and 汉 alternate between Kanji and Hanzi runs.'
        yield f'native-pair/{key}','','-old','-new',v,u,key[0],a,b,note+' Automatic mode removes each character-set switch. Both images passed all eight reader builds.'

    yield ('native-fast/L-9','','-declared','-auto',9,8,'L',1856,1537,
           'The declared plan fills 9-L exactly. No shift can improve it under the declared rules. '
           'Allowing automatic detection saves a version. All eight reader builds agree on the text.')

    for e,n,v,a,b in [('L',411,39,21637,6881),('H',118,37,8452,3072),
                      ('M',285,38,15967,5243),('Q',171,37,10837,3761)]:
        yield (f'core-cycle/{e}-{n}','','-old','-new',v,20,e,a,b,
               'With explicit character-set declarations, the readers force frequent switches. Automatic detection lets the opening characters share a single Hanzi segment. Other readers returned different text.')
    for e,m,v,u,a,b in [('M',270,37,19,15334,5006),('Q',183,38,20,11419,3875),
                        ('H',133,39,21,9169,3225),('L',410,39,20,21634,6826)]:
        yield (f'core-suffix/{e}-{m}','','-old','-new',v,u,e,a,b,
               'An 80-character ending forces frequent changes under explicit declarations. Automatic detection leaves the opening Hanzi run intact. The two pinned readers recover both versions.')
    for e,v,u,a,b in [('L',13,8,2974,1519),('H',20,14,2890,1538),('Q',18,12,2942,1575),('M',15,10,2924,1570)]:
        yield (f'core-implicit/{e}-{v}-{u}','','-old','-new',v,u,e,a,b,
               'The first plan requires explicit character-set declarations. The smaller plan relies on automatic detection in the two tested readers. Other readers returned different text.')
    yield 'core-word-examples/a2e3','','-before','',20,19,'H',2729,2720,'Switching 憊 to Kanji turns a one-bit overflow into eight spare bits.'
    yield 'core-word-examples/ed98','','-before','',21,20,'H',3086,3075,'Switching 鉉 to Byte avoids opening a Kanji segment.'
    yield 'core-native/11-L-55','','-native','-best',12,11,'L',2614,2559,'Five words join Byte runs. The first plan requires native modes wherever available in the table.'
    yield 'core-byte-join/11-L','','-0','-3',12,11,'L',2625,2592,'Three Kanji words join neighboring Byte segments.'
    yield 'core-euro/3176','','-kanji','-byte',19,18,'Q',3187,3176,'The word 帑 joins a neighboring Byte segment.'
    yield 'core-four-curve/171','','-byte','-kanji',20,19,'H',2737,2728,'The isolated ∥ word changes from Byte to Kanji.'
    yield 'parallel-seam/yen','-input','-old','-new',40,29,'L',22512,12597,'Allowing the reader-specific ∥ spelling changes the best segmentation of the entire input.'
    for v,e,d in ((13,'M',2672),(16,'Q',2600),(18,'H',2504),(19,'H',2718)):
        yield f'core-byte-join/{v}-{e}','','-0','-3',v+1,v,e,d+33,d,'Three Kanji words join neighboring Byte segments.'


def build():
    styles,buttons,items = [],[],[]
    for i,(stem,inp,old,new,v,u,e,a,b,desc) in enumerate(cases()):
        text,h = (OUT/(stem+inp+'.txt')).read_text(encoding='utf8').split('\n')[:2]
        raw = bytes.fromhex(h)
        assert capacity(v-1,e)<a<=capacity(v,e) and (u==1 or capacity(u-1,e)<b) and b<=capacity(u,e)
        sides = (17+4*v,17+4*u)
        saving = 100*(1-(sides[1]/sides[0])**2)
        scale = min(9,370//(sides[0]+2*BORDER))
        figures = []
        for label,ext,k,d in [('Before',old,v,a),('Optimized',new,u,b)]:
            path = OUT/(stem+ext+'.png')
            png = path.read_bytes()
            verify(png,text,raw,e,k)
            uri = 'data:image/png;base64,'+b64encode(png).decode()
            side = 17+4*k
            width = (side+2*BORDER)*scale
            figures.append(f'<figure><span class="k">{label}</span>'
                           f'<div class="frame"><img src="{uri}" style="width:{width/3.7:.7f}%" '
                           f'alt="Version {k}, correction {e}"></div>'
                           f'<figcaption><b>{k}-{e} · {side} × {side}</b>{d:,} bits · '
                           f'<a href="{uri}" download="{path.name}">Save PNG</a></figcaption></figure>')
        checked = ' checked' if not i else ''
        tag = {41:'Exact fill',42:'Shortest',49:'Hanzi',50:'达·芬奇',51:'中国·北京',
               59:'一路平安',60:'漢汉 × 5'}.get(i,'')
        lead = tag+' · ' if tag else ''
        buttons.append(f'<label><input type="radio" id="case{i}" name="case"{checked}>'
                       f'<span>{lead}{v} → {u} {e} · {a-b:,} bits</span></label>')
        styles.append(f'main:has(#case{i}:checked) .case{i}'+'{display:block}')
        first = ' H0' if i==0 else ''
        items.append(f"""<article class="case{i}{first}">
<div class="summary"><b>{saving:.2f}% less grid area</b><span>{b:,} of {capacity(u,e):,} bits in {u}-{e}</span></div>
<p>{desc}</p><div class="cards">{''.join(figures)}</div>
<details><summary>Inspect the shared input · {len(text)} Unicode scalars and {len(raw)} bytes</summary>
Text<code dir="auto">{escape(text)}</code>Raw bytes in hexadecimal<code>{h}</code>
SHA-256 of the bytes<code>{sha256(raw).hexdigest()}</code></details></article>""")
    assert len(items)==89
    def group(i,j,title):
        return '<fieldset><legend>'+title+'</legend>'+''.join(buttons[i:j])+'</fieldset>'
    groups = group(0,4,'Three characters ahead · Java changes the middle dot')
    groups += group(4,8,'Shortest reductions · Java changes the middle dot')
    groups += group(8,12,'Starting versions up to 27 · Java changes the middle dot')
    groups += group(12,17,'Minimum bits at a lead of three · Java changes the middle dot')
    groups += group(17,22,'Sharp prices on 3,450 queue states · Java changes the middle dot')
    groups += group(22,24,'One-bit overflows · Java changes the middle dot')
    groups += group(24,27,'Peaks of five and four · Java changes the middle dot')
    groups += group(27,32,'Fixed lead cycles · all eight reader builds agree')
    groups += group(32,36,'Earlier twelve-cell loops · Java changes the middle dot')
    groups += group(36,43,'Two characters ahead · all eight reader builds agree')
    groups += ('<details><summary>46 earlier comparisons, including automatic decoding</summary>'+
               group(43,49,'Explicit declarations in both images')+
               group(49,59,'Hanzi · Java changes the middle dot')+
               group(59,66,'Automatic mode · all eight reader builds agree')+
               group(66,89,'Other fixed inputs')+'</details>')
    head = HEAD.replace('Nine bits for one version','Fixed-input reductions').replace('303px','370px')
    PAGE.write_text(head+'\n'.join(styles)+"""
}
label span{width:auto;padding:0 11px;font-size:14px}
form{display:block}fieldset{margin:10px 0}form details{padding:6px 0 12px}.cards figure{min-width:0}.frame{width:min(100%,370px)}
</style></head><body><main>
<header><small>QR Model 2 &nbsp; / &nbsp; Verified pairs</small>
<h1>Smaller QR codes with the same bytes</h1>
<p>Choose a pair to compare two encodings of the same input at the same error correction level.
Each button shows the version change, correction level and bits saved. The first 43 pairs keep explicit character-set declarations. In the smaller symbol the readers can reach character boundaries at different times.</p></header>
<form>"""+groups+
        '</form>'+''.join(items)+"""
<footer>Both images in each pair passed zxing-cpp 2.3.0 Plain with exact bytes and
@zxing/library 0.23.0 on Node 24.22.3. Other readers may disagree.
Area excludes the white quiet zone. Open this file in a current browser to switch examples.</footer>
</main></body></html>""",encoding='utf8')
    print('Verified all 178 images',sha256(PAGE.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build()
