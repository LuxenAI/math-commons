"""Check the competing meanings of a single Kanji cell with public implementations."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory

from PIL import Image
import zxingcpp

import emit

JAR_HASH = '1d1aef3caea19387e7dd8034835054bab83db57a02b69cfc6dbc849746f0be21'
JAVA = """
import io.nayuki.qrcodegen.QrSegmentAdvanced;
class Kanji {
  public static void main(String[] args) {
    for (String s : args) System.out.println(s+" "+QrSegmentAdvanced.isEncodableAsKanji(s));
  }
}
"""


def check(jar):
    import segno
    assert segno.__version__=='1.6.6'
    assert sha256(jar.read_bytes()).hexdigest()==JAR_HASH
    with TemporaryDirectory() as folder:
        src = Path(folder)/'Kanji.java'
        src.write_text(JAVA)
        lines = check_output(['java','-cp',jar,src,'∥','‖']).decode().splitlines()
        assert lines==['∥ false','‖ true']
        print('Nayuki 1.8.0 isEncodableAsKanji',lines)

    def symbol(s):
        return segno.make_qr(s,mode='kanji',encoding='shift_jis',error='L',boost_error=False)

    try:
        symbol('∥')
    except UnicodeEncodeError:
        print('Segno 1.6.6 with Shift JIS rejects U+2225')
    else:
        raise AssertionError('Unexpected Shift JIS spelling')
    single = symbol('‖')
    assert single.designator=='1-L' and single.matrix==symbol(b'\x81a').matrix
    print('Segno produces identical matrices for U+2016 and 81 61')
    matrix = [list(map(bool,row)) for row in single.matrix]
    js = json.loads(check_output(['node',emit.READ_JS],input=json.dumps(matrix).encode()))
    buf = BytesIO()
    single.save(buf,kind='png',scale=6,border=4)
    image = Image.open(BytesIO(buf.getvalue())).convert('L')
    result = zxingcpp.read_barcode(image,formats=zxingcpp.BarcodeFormat.QRCode,
                                  text_mode=zxingcpp.TextMode.Plain,is_pure=True)
    assert js==['∥','L'] and (result.text,result.bytes,result.ec_level)==('‖',b'\x81a','L')
    print('Single-cell 1-L, JS U+2225, C++ U+2016 and bytes 81 61')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check(Path(sys.argv[1]))
