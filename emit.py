"""Encode supplied Model 2 segments, then verify the actual PNG with two readers."""
from importlib.metadata import version as package_version
from io import BytesIO
from itertools import zip_longest
import json
from pathlib import Path
import subprocess

from PIL import Image
import qrcode
from qrcode import base, constants, util
import zxingcpp


LEVELS = {k: getattr(constants, 'ERROR_CORRECT_' + k) for k in 'LMQH'}
READ_JS = Path(__file__).with_name('read.js')
COUNT_BITS = {
    1: (10, 12, 14), 2: (9, 11, 13), 4: (8, 16, 16),
    8: (8, 10, 12), 13: (8, 10, 12),
}
BOX, BORDER = 6, 4


def _pair(mode, hi, lo):
    if mode == 8 and 0x40 <= lo <= 0xfc and lo != 0x7f:
        if 0x81 <= hi <= 0x9f:
            return (hi - 0x81) * 0xc0 + lo - 0x40
        if 0xe040 <= (hi << 8 | lo) <= 0xebbf:
            return (hi - 0xc1) * 0xc0 + lo - 0x40
    if mode == 13 and 0xa1 <= lo <= 0xfe:
        # Limit the first block to rows the pinned JS reader unpacks as A1..A4.
        if 0xa1 <= hi <= 0xa4:
            return (hi - 0xa1) * 0x60 + lo - 0xa1
        if 0xb0 <= hi <= 0xfa:
            return (hi - 0xa6) * 0x60 + lo - 0xa1
    raise ValueError(f'Invalid double-byte pair for mode {mode}')


def stream(version, segments):
    """Unpadded data bits. An ECI is emitted on each change of assignment."""
    if not 1 <= version <= 40:
        raise ValueError('Expected version 1 through 40')
    band = int(version >= 10) + int(version >= 27)
    bits = util.BitBuffer()
    active = 0
    for eci, mode, data in segments:
        if eci != active:
            if not 0 < eci < 128:
                raise ValueError('Only one-byte ECI assignments with no implicit reset')
            bits.put(7, 4)
            bits.put(eci, 8)
            active = eci
        if mode not in COUNT_BITS or not isinstance(data, bytes) or not data:
            raise ValueError('Expected a supported mode and nonempty bytes')
        bits.put(mode, 4)
        if mode == 13:
            bits.put(1, 4)
        n, rem = divmod(len(data), 2 if mode in (8, 13) else 1)
        width = COUNT_BITS[mode][band]
        if rem or n >= 1 << width:
            raise ValueError('Invalid segment length')
        bits.put(n, width)
        if mode in (8, 13):
            for i in range(0, len(data), 2):
                bits.put(_pair(mode, data[i], data[i+1]), 13)
        else:
            util.QRData(data, mode=mode).write(bits)
    if not len(bits):
        raise ValueError('Expected data segments')
    return bits


def _codewords(bits, blocks):
    """Interleave QR data and Reed-Solomon parity, including all-zero blocks."""
    chunks = []
    offset = 0
    for block in blocks:
        end = offset+block.data_count
        chunks.append(bits.buffer[offset:end])
        offset = end
    if len(bits)!=8*offset:
        raise ValueError('Data length does not match the QR block layout')
    if all(map(any,chunks)):
        return util.create_bytes(bits,blocks)

    # qrcode's polynomial division calls glog(0) for a zero dividend.
    # Its remainder is exactly zero. Encode the other blocks independently.
    parity = []
    for data,block in zip(chunks,blocks,strict=True):
        n = block.data_count
        if not any(data):
            parity.append([0]*(block.total_count-n))
        else:
            part = util.BitBuffer()
            for byte in data:
                part.put(byte,8)
            parity.append(util.create_bytes(part,[block])[n:])
    return [x for group in (chunks,parity) for column in zip_longest(*group)
            for x in column if x is not None]


def _make(bits, level, version):
    ec = LEVELS[level]
    blocks = base.rs_blocks(version, ec)
    cap = 8 * sum(b.data_count for b in blocks)
    if len(bits) > cap:
        raise ValueError(f'{len(bits)} data bits exceed {cap} bits at {version}-{level}')
    bits.put(0, min(4, cap - len(bits)))
    bits.put(0, -len(bits) % 8)
    for i in range((cap - len(bits)) // 8):
        bits.put(0x11 if i % 2 else 0xec, 8)
    qr = qrcode.QRCode(version=version, error_correction=ec, box_size=BOX, border=BORDER)
    qr.data_cache = _codewords(bits, blocks)
    qr.make(fit=False)
    buf = BytesIO()
    qr.make_image().save(buf, format='PNG')
    return buf.getvalue()


def verify(png, text, raw, level, version):
    """Check text and level in both readers and concatenated bytes in zxing-cpp."""
    if package_version('zxing-cpp') != '2.3.0':
        raise RuntimeError('Replay requires zxing-cpp 2.3.0')
    image = Image.open(BytesIO(png)).convert('L')
    side = (17 + 4 * version + 2 * BORDER) * BOX
    if image.size != (side, side):
        raise ValueError('Unexpected PNG dimensions')
    result = zxingcpp.read_barcode(image, formats=zxingcpp.BarcodeFormat.QRCode,
                                    text_mode=zxingcpp.TextMode.Plain, is_pure=True)
    if result is None or not result.valid:
        raise ValueError('zxing-cpp could not decode QR')
    if (result.text, result.bytes, result.ec_level) != (text, raw, level):
        raise ValueError('zxing-cpp text, bytes or correction level mismatch')
    centers = range(BORDER * BOX + BOX // 2, side - BORDER * BOX, BOX)
    pixels = image.load()
    modules = [[pixels[x, y] < 128 for x in centers] for y in centers]
    js = subprocess.run(['node', str(READ_JS)], input=json.dumps(modules).encode(),
                        capture_output=True, check=True, timeout=20)
    if json.loads(js.stdout) != [text, level]:
        raise ValueError('ZXing JS text or correction level mismatch')


def render(text, raw, level, version, segments):
    """Return verified PNG bytes for a fixed content, level and Model 2 version."""
    segments = list(segments)
    if b''.join(x for _, _, x in segments) != raw:
        raise ValueError('Segment bytes differ from required raw payload')
    png = _make(stream(version, segments), level, version)
    verify(png, text, raw, level, version)
    return png
