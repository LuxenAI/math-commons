"""Base version 10 witnesses in the exact-byte reversible grammar."""
from optimize import certify, solve, capacity
from projection import floor
from cuts import proofs


def shifted(n, extra=0):
    text = 'ط·”¤§¤ГУг'
    raw = bytes.fromhex('d8b7a1a4a1b1a4a7a4c3d3e3')
    block = ('蜚沣'*n)[:n]
    text += block + 'гУø' + 'a'*extra
    raw += block.encode('gb2312') + bytes.fromhex('d3c3b8') + b'a'*extra
    return text, raw


def example(level):
    if level in ('Q', 'H'):
        native, tail = {
            'Q': ('”ぁ堡§ぁ欷∫ぁ窑÷ぁ陇”陇”¤””琛±§', 'иЎ±§и§ц§іСџ'),
            'H': ('”ぁ±ぁ”坤', 'ЎЎ±Р¤Ў§ФЎгЎг°°ААРРЏ'),
        }[level]
        return ('ط·'+native+tail,
                bytes.fromhex('d8b7a1a4')+native.encode('gb2312')+tail.encode('cp1251'))
    return shifted({'L': 39, 'M': 29}[level])


def verify():
    for level in 'LMQH':
        args = example(level)
        x = solve(*args, 0, False).bits
        v, mid, _ = certify(*args, level, False)
        w, low, _ = certify(*args, level, True)
        assert v == 10 and w < 10
        assert x > capacity(9, level) and mid.bits <= capacity(10, level)
        assert floor(*args, 0) == low.bits
        cert = list(proofs(*args, False))
        assert cert[0]['bits'] == x and cert[1]['bits'] == mid.bits
        print(level, x, mid.bits, low.bits, v, w, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
