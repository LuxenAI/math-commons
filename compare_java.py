"""Reproduce a text-only prior-art comparison on the 460-bit Q input."""
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
from subprocess import CalledProcessError, run
from urllib.request import urlopen

from PIL import Image
import zxingcpp

from emit import BOX, BORDER, verify
from hanzi_swap import example

ROOT='https://repo.maven.apache.org/maven2/'
JARS={
    'com/google/zxing/core/3.5.3/core-3.5.3.jar':
    '8d8064c1636fdaef7189dd9055c7d59950a8940a12f2293956446ec3c109fd82',
    'io/nayuki/qrcodegen/1.8.0/qrcodegen-1.8.0.jar':
    '1d1aef3caea19387e7dd8034835054bab83db57a02b69cfc6dbc849746f0be21',
}


def download():
    folder=Path('.tmp/java-comparison')
    folder.mkdir(parents=True,exist_ok=True)
    paths=[]
    for name,digest in JARS.items():
        path=folder/Path(name).name
        if not path.exists():
            with urlopen(ROOT+name,timeout=30) as response:
                data=response.read()
            if sha256(data).hexdigest()!=digest:
                raise ValueError(name)
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
        paths.append(str(path))
    return os.pathsep.join(paths)


def grids(text, level='Q'):
    # Only the text is given to either public encoder. No private
    # text or bytes leave this machine.
    result=run(['java','--class-path',download(),'Compare.java',level],
               input=text.encode('utf8'),capture_output=True,check=True)
    lines=iter(result.stdout.decode('ascii').splitlines())
    for engine in ('ZXing','Nayuki'):
        size=next(lines)
        if size=='WriterException':
            yield engine,None,None,None,None
            continue
        if engine=='Nayuki' and size.startswith('DataTooLongException '):
            print(engine,size,flush=True)
            yield engine,None,None,None,None
            continue
        n=int(size)
        width=n+2*BORDER
        rows=[]
        modules=Image.new('L',(width,width),255)
        for y in range(n):
            row=next(lines)
            assert len(row)==n and set(row)<={'0','1'}
            rows.append([c=="1" for c in row])
            for x,c in enumerate(row):
                if c=='1':
                    modules.putpixel((x+BORDER,y+BORDER),0)
        symbol=modules.resize((width*BOX,)*2,Image.Resampling.NEAREST)
        z=zxingcpp.read_barcode(symbol,formats=zxingcpp.BarcodeFormat.QRCode,
                                text_mode=zxingcpp.TextMode.Plain,is_pure=True)
        yield engine,n,symbol,rows,z
    assert next(lines,None) is None


def check():
    text,raw=example('Q')
    controls=[('ZXing',37,49,False),('Nayuki',45,77,True)]
    for (engine,grid,length,js),(name,n,symbol,_,z) in zip(controls,grids(text),strict=True):
        assert engine==name and n==grid
        assert z and z.valid and (z.text,z.ec_level)==(text,'Q')
        assert len(z.bytes)==length and z.bytes!=raw
        out=BytesIO()
        symbol.save(out,format='PNG')
        try:
            verify(out.getvalue(),text,z.bytes,'Q',(n-17)//4)
        except CalledProcessError as err:
            assert not js and b'FormatException' in err.stderr
        else:
            assert js
        print(engine,'grid',n,'C++ text and Q passed, JS text and Q',js,
              'payload differs',length,'bytes',z.bytes.hex())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
