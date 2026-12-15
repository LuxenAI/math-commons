"""Audit declared byte tables on both pinned readers in batches."""
import json
import subprocess
from io import BytesIO
from PIL import Image
import zxingcpp
from emit import _make,stream
from mappings import alphabet,units,CODECS,SHARED,HANZI,PLAIN


def js(rows):
    script = """
    const E = require('@zxing/library/cjs/core/common/CharacterSetECI').default;
    const rows = JSON.parse(require("fs").readFileSync(0,"utf8"));
    const diff = [];
    for(const [key,data] of Object.entries(rows)) {
      const name = E.getCharacterSetECIByValue(Number(key)).getName();
      const dec = new TextDecoder(name);
      for(const [str,hex] of data) {
        const actual = dec.decode(Buffer.from(hex,"hex"));
        if(str!==actual) diff.push([key,str,hex,actual]);
      }
    }
    process.stdout.write(JSON.stringify(diff));
    """
    data = {e:[(c,b.hex()) for c,b in pairs] for e,pairs in rows.items()}
    return json.loads(subprocess.check_output(['node','-e',script],input=json.dumps(data).encode()))


def cpp(e,mode,pairs):
    raw = b''.join(b for _,b in pairs)
    text = ''.join(c for c,_ in pairs)
    bits = stream(40,[(e,mode,raw)])
    png = _make(bits,'L',40)
    result = zxingcpp.read_barcode(Image.open(BytesIO(png)).convert('L'),
                                   text_mode=zxingcpp.TextMode.Plain,is_pure=True)
    assert result and result.valid and result.bytes==raw
    if result.text==text:
        return []
    if len(result.text)!=len(text) and len(text)>1:
        mid=len(text)//2
        return cpp(e,mode,pairs[:mid])+cpp(e,mode,pairs[mid:])
    if len(text)==1:
        return [(e,text,raw.hex(),result.text)]
    return [(e,c,b.hex(),u) for (c,b),u in zip(pairs,result.text) if c!=u]


def main():
    rows = {e:[] for e in CODECS if e!=26}
    for c,_ in alphabet():
        for e,b in units(c).items():
            if e!=26:
                rows[e].append((c,b))
    d = js(rows)
    print('JS inconsistencies',len(d),d[:35],flush=True)
    groups = [(e,4,pairs) for e,pairs in rows.items()]
    groups += [(29,13,list(HANZI.items())),(30,13,list(SHARED.items()))]
    errors = []
    for e,mode,pairs in groups:
        for i in range(0,len(pairs),1400):
            errors.extend(cpp(e,mode,pairs[i:i+1400]))
    print('CPP inconsistencies',len(errors),errors[:40])
    assert not d and not errors


if __name__=='__main__':
    main()
