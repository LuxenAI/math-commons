"""Verify fixed-payload 40-L to 29-L encodings against forward and reverse prices."""
import json
from pathlib import Path

from optimize import capacity
from parallel_nine import check
from parallel_reverse import verify as backward

OUT = Path('out/parallel-limit')
TARGETS = {
    'short': (681,822,22521,12812,12805),
    'light': (680,821,22513,12836,12829),
    'earlier': (673,819,22513,13017,13010),
    'digits': (679,825,22551,13055,13048),
    'boundary': (676,821,22497,13048,13041),
    'window6': (674,822,22497,13049,13042),
    'window5': (696,835,22497,13050,13043),
    'window4': (689,827,22497,13051,13044),
    'window3': (694,835,22497,13052,13045),
    'window2': (697,835,22497,13053,13046),
    'window1': (687,826,22497,13054,13047),
    'fill': (677,824,22497,13055,13048),
}


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    data = {k:check(k,TARGETS,29,OUT,'parallel_limit.json') for k in TARGETS}
    (OUT/'prices.json').write_text(json.dumps(data,indent=2)+'\n')
    window = [v['bounds'] for k,v in data.items() if k.startswith('window') or k=='fill']
    cap = capacity(29,'L')
    assert cap==13048 and capacity(39,'L')==22496
    assert [row['kanji'][-1] for row in window]==list(range(cap-6,cap+1))
    assert all(row['without'][-1]==capacity(39,'L')+1 for row in window)
    assert all(row['byte'][-1]>cap for row in window)
    assert data['boundary']['versions']==[40,29,29]
    assert data['light']['versions']==[40,29,29]
    print('All seven prices attained. Minimum saving for 40-L to 29-L is 9449 bits.')
    backward(OUT)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
