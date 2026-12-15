"""Reproducible exact-byte witnesses. Synthetic text unless specified."""


def cycle(n, extra=0):
    if n < 32 or extra < 0:
        raise ValueError
    k,r = divmod(n-32,4)
    a = 'ˇĪˇĻˇŠˇĐ'+'ˇŠˇĐ'*k+('ˇ' if r>=2 else '')
    b = ('Р' if r>=2 else '')+'ЗРЧРзРчРїРПРЯРпРяР’ВВ\xa0'+('Я' if r%2 else '')
    text = 'ط·'+a+b+'a'*extra
    raw = bytes.fromhex('d8b7a1a4')+a.encode('iso8859_4')+b.encode('cp1251')+b'a'*extra
    assert len(text)==n+extra and len(raw)==n+extra+2
    return text,raw


def section(k):
    a = '€ЎБ€ЎС€ЎшЎјЎМЎЬЎм§ЇЇЏ'
    b = 'ŹŹĘĘÆÆ'+'ŻŻĘĘÆÆ'*k+'ŻŻĘĆø'
    text = 'ط·”'+a+b
    raw = bytes.fromhex('d8b7a1a4a1b1')+a.encode('cp1251')+b.encode('iso8859_13')
    assert len(text)==35+6*k and len(raw)==len(text)+3
    return text,raw


def hotel():
    return 'ﾎﾃﾙ駅前馆',bytes.fromhex('cec3d98977c7b0b9dd')


END = {'L':591,'M':467,'Q':333,'H':255}
START = {'L':563,'M':444,'Q':317,'H':245}
