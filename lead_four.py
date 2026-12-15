"""Build actual symbols with a four-scalar offset. See LEAD_FOUR.md."""
from fractions import Fraction
from pathlib import Path

from five_versions import audit, price, routes, sample
from lag_even import sample as cycle
from orbit import version
from transfer_floor import transfer, window

HEAD = (
    '€”±÷≤●∵◆↑∧＿腑葉靴悒鲣唾梏麇特景劓崽睥再疼构№№∮∮±±腽腽鋺鋺琥琥剡剡每每藩藩·×·×·'
    '≠·≠·☆·☆·∵·∵·◆·◆·↑·↑·∥·∥·♂·♂·■·■·←·←·∩·∩·℃·℃',
    bytes.fromhex(
        '80a1b1a1c0a1c2a1dca1f1a1dfa1f4a1fca1c48151b8ad9774d1a59ca3f6e4cdd99e87f7e5ccd8be'
        'b0d8e6e1cceea2d4d9ccdbb9b9a1eda1eda1d3a1d3817d817debf0ebf0e7fae7fae0e6e0e6d8dfd8'
        'dfc3bfc3bfb7aab7aaa1a4a1c1a1a4a1c1a1a4a1d9a1a4a1d9a1a4a1eea150a1eea1a4a1dfa1a4a1'
        'dfa1a4a1f4a150a1f4a150a1fca150a1fca1a4a1cea1a4a1cea1a4a1e1a1a4a1e1a1a4a1f6a150a1'
        'f6a1a4a1fba1a4a1fba1a4a1c9a1a4a1c9a1a4a1e6a150a1e6'
    ),
)
TAIL = (
    '·⊥·⊥”¤⊥”¤⊥§↑￥§¤￥∫∧＄∫¤＄臧∞∠臧¤∠媛◇♀媛¤♀娟∬♀娟¤♀魎∬♀魎¤♀鲁聊鲡聊'
    '糧殖他聊韆遂坻聊畏邋蕃聊裘槫铗聊遷槫剪聊酊槫熟聊哨槫坎聊辣槫臻聊辣槫旅聊煞嗷聊煞先殖伢郦遂免妨邋集溥'
    '槫集癌槫集骨槫集嘎槫集蜃槫集盡槫集所槫集杰槫集鹞槫集照槫集亮槫集謠槫集揞弯揞俔蓑飕坯弛矗啼提磬瓊縺帙'
    'せス荘醑蕉蓿崖豈比亥',
    bytes.fromhex(
        'a1a481dba1a4a1e6a1b1a1e8a1cda1b1a4a1cda1eca1fca3a4a1eca4a3a481e7a1c4a1e781e7a4a1'
        'e7eab0a1dea1cfeab0a4a1cfe6c2a1f3818ae6c2a1e8a1e29b4e81e8818a9b4ea1e8a1e2e9b281e8'
        '818ae9b2a1e8818ac2b3e3d6f6e2e3d697c69042cbfbb2e1e8e6908bdbe6e3d688d8e5e594d7e3d6'
        'f4c39ee5eef2e3d6914ae5e5bcf4b2e1f4fa9ee5caece3d68fa3e5e5bfb2e3d6e7859ee5d5e9e3d6'
        'e7859ee597b7c1c4c9b7e0bbe3d6c9b790e69042d8f3dbaa908b96c6b7c1e5e5b6b0e4dfe5e5b6b0'
        'b0a9e5e5b6b0b9c7e5e5b6b0b8c2e5e5b6b0f2d79ee58f57e1b69ee58f57cbf99ee58f579e5e9ee5'
        '8f57f0ce9ee58f57d5d5e5e5b6b0c1c1e5e5b6b0e68f9ee5bcafe68f9ecde4deee98d5cbf2ecacc5'
        'f7b3dab4a3cce4cce1ede0e0f9e3819be382b983589191f5afbdb6e4f0d1c2e6af94e4baa5'
    ),
)
text,start,end = cycle(2)
BODY = text,start+end
CASE = HEAD,BODY,TAIL
OUT = Path('out/lead-four')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    table = transfer(*CASE)
    print(table,flush=True)
    assert table.zero==(7247,7721,8003)
    assert table.start=={(4,0):(2326,2462,2542),(0,0):(2880,3072,3182)}
    assert table.repeat=={(4,0):{(4,0):(399,413,419)},(0,0):{(0,0):(971,1037,1083)}}
    assert table.finish=={(4,0):(5320,5672,5880),(0,0):(5349,5720,5908)}
    assert table.max_block==42
    whole = window(sample(CASE,14))
    assert whole==({(0,0):(12833,13503,13869)},42)
    print('Whole input',whole,flush=True)
    routes(CASE,table,15)
    for n in range(1,16):
        assert price(table,n,0)==(7258+971*n,7755+1037*n,8007+1083*n)
        assert table.price(n)==(7247+399*n,7721+413*n,8003+419*n)
    for level,expected in zip('LMQH',((14,40,30),(9,40,32),(4,39,34),(1,38,36)),strict=True):
        choices = []
        for n in range(1,16):
            a,b = (version(price(table,n,k),level) for k in range(2))
            if a:
                assert b and n<15
                choices.append((1-Fraction(4*b+17,4*a+17)**2,n,a,b))
        saving,n,a,b = max(choices)
        assert (n,a,b)==expected
        audit('four',CASE,table,n,level,a,b,OUT)
        print(level,'grid reduction',f'{100*float(saving):.6f}%',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
