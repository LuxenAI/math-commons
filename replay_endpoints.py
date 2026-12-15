"""Audit saved 660–663 L, 548–550 M and 448–451 Q coverage. Use expanded_prices.py to rerun traversal."""
from hashlib import sha256
from pathlib import Path

from expanded_prices import cases

CHECKS = (
    ('Q', 451, 7144, 178, 11, (1069418352, 238096209),
     '98a0a6c60a84911fffabb76407dd85eaa313b4441bf53a4baa533921e5d05048',
     'bc8ad1be9ce32e7c134abe659bb2acb377397f335b08f2ec4e43348e89328915',
     '742ecf8ff896507ff9a58a01c800f385346f1c2db3d21f8f9da8915b56a996d4'),
    ('L', 663, 3698, 512, 0, (4709454446, 447806976),
     'ccf4c8c6c60b54c1a96edc73a91622dff85b447e8fc8517cf896287cf604f56c',
     '455fa45b9db738c60369e732f189673e3a3a6d43f37366271555df2a366628f2',
     '491e27164d1762b284db8f681ec08e0ee011ca0c185f2ad8c9142811870e7390'),
    ('Q', 450, 6515, 194, 6, (2204574267, 2165939429),
     '5a59093f93dd1f16d88c14baf299f34db8d5e5ffb2215bd37fff60b9ce0303f2',
     '810e07afc3868d55b8f10b4708838b66175ae8597241ca693fa3b67a1f19e35d',
     '46ba8bad89951a3ebbaa213aa4d4fb99543ebd8a639530ec4abc660ccfe89411'),
    ('M', 550, 4568, 458, 9, (1125624833, 1956830521),
     'eb31f40225541ff0fc35cff4f30812278b064117655d878d349e5f86288df6ed',
     '27115d6c631b05c41b72b0dc0fd7a4f98bcf1cd5596501b8f4de462d670982f9',
     '3165400807022286f425334092440ebb1f1ed95b96d1a77771b8ea4a98bbad1e'),
    ('L', 662, 3418, 488, 0, (2019982564, 2522381006),
     'ae50135833be9a7b2f01d085e72553fbb7c875d8e7b4c9b36d1222aab9ef8f12',
     'a12a68c00c97368674aef7f9e83bd5528d9308d74bc707473f1024b5f931f4c3',
     '1c2bbf689fd14bebf66545d5f7a66ced567cf9851d9dd6d76b48415c4ebe3348'),
    ('Q', 449, 5448, 143, 1, (515787199, 2607024847),
     '300e495bf7a52c2391a88d57094b444f93dacd6a06b17f6032864574d62c550e',
     'ec6a41c1dccca36f8fe21526c6071b65252017413ade5a2fd49e4b730c630834',
     '0196fb8acac0eba1395a7ee10557111ef460ff1233f12b928bf1cef7e96a527f'),
    ('M', 549, 3833, 396, 7, (742296230, 1943421267),
     'b0cb4873a9cd3c145d60f221a2a77603a16dd168558814b8240ef6667d25f3e8',
     '2f87f659f3fbd0f76cc65e4dd59c94d386b44f52682f7bd9466c532baae3b676',
     '4c71a882e3e4e6ff25ce38cdbf70b7fca68a84749097c8690830a8a38e174031'),
    ('L', 661, 2847, 350, 0, (1095951170, 73778745),
     '71a02694052d1cf521cc021eef2994df59c1e41639644cc2173fa44db3fc0855',
     '95a0d4dfd93e3e9e241db37e774dafe442eaa66c31f09c188573a5143d7a9c24',
     '31d9670b58a8f918d39cfc2a58bdae12bad84f72f1be13ce822608a7e882bcb9'),
    ('Q', 448, 4682, 158, 8, (333987448, 111120990),
     '59740077e94492eb12d5af633d544548d96df98d077c172936582607c35c5b67',
     '639458b266a4eaa64b6b3a347bf573756a2f6a566faaff111355f58ed4ffc53e',
     '7690f198d2b49cea86576ce2ce085b9a9f7c6c1a41743793e37cc4a84415fc57'),
    ('L', 660, 2322, 387, 6, (1014828636, 18266360),
     '37b7f372a26f76763dec797041c05b7c5cecefc213fdbd4c3d37911935eb2872',
     'fe9e50add6cb98b6aee188939f44df104f4b1285cb8cc1177eb228ef5be41468',
     '18fc3c96f8da05337ca2d0fcf42ef6c465a5a58a442483b983c057220a4e211e'),
    ('M', 548, 3142, 396, 12, (504427138, 144064222),
     'c35d05b201f436d6989cac275d54bf2c86d3b7e307bfb101babe610416a46559',
     '1ed3c3bc3c1c96774fb8f7b7e52ca93be4e1d1ec20c7afc14cecada0adff2b30',
     'a2f640d4a5530cd376d699b95162601079c71f7b4c578ef508562b705480a0a8'),
)


def digest(rows):
    return sha256(''.join(' '.join(map(str,r))+'\n' for r in rows).encode()).hexdigest()


def check(level, price, n, b, retries, totals, inputs, tests, archive):
    gb, patterns = cases(level,price,tight=True)
    assert (len(patterns),len(gb)) == (n,b)
    assert (digest(patterns),digest(gb)) == (inputs,tests)
    file = Path('out')/f'replay-{level}{price}.txt'
    print(level,price,'input lists match',n,'patterns and',b,'GB tests',flush=True)
    if not file.exists():
        raise FileNotFoundError(f'{file} requires the saved run in the checkpoint archive')
    assert sha256(file.read_bytes()).hexdigest() == archive
    lines = iter(file.read_text().splitlines())
    assert next(lines) == f'{level} {price}, {b} GB tests and {n} header patterns, tight'
    counts, extra = [0,0], 0
    for header, cells, _, words, t, *_ in patterns:
        for rev in (0,1):
            line = next(lines)
            if line.startswith('Rechecked'):
                assert line == f'Rechecked exact Byte counts {cells} {words} {t}'
                extra += 1
                line = next(lines)
            prefix = f'Headers {header} reverse {rev} visits '
            assert line.startswith(prefix) and line[len(prefix):].isdigit()
            counts[rev] += int(line[len(prefix):])
    assert tuple(counts) == totals and extra == retries
    for text in ('1804804 marked 11241','1348427 marked 9368'):
        assert next(lines) == f'Byte prefix visits {text} peak 3'
    for cells, *_ in gb:
        fields = next(lines).split()
        assert fields[::2][:3] == ['Cells','prefixes','marked']
        assert fields[1] == str(cells) and fields[6:8] == ['suffix','visits']
        assert len(fields) == 9 and all(fields[j].isdigit() for j in (3,5,8))
    assert list(lines) == ['All GB2312 cases excluded',f'Excluded {price} for {level}']
    print('Visits forward and reverse',*counts,'exact retries',extra,'saved coverage complete')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for row in CHECKS:
        check(*row)
