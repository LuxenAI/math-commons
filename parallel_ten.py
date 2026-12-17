"""Verify every one-cell crossing of the 30-L capacity and a tight ten-version drop."""
import json
from pathlib import Path

from optimize import capacity
from parallel_nine import check

OUT = Path('out/parallel-ten')
TARGETS = {
    'first':(669,807,22513,13700,13693),
    'fill':(671,810,22497,13887,13880),
    'window1':(686,823,22497,13886,13879),
    'window2':(681,819,22497,13885,13878),
    'window3':(670,809,22497,13884,13877),
    'window4':(686,823,22497,13883,13876),
    'window5':(687,825,22497,13882,13875),
    'edge':(677,816,22497,13881,13874),
}


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    data = {k:check(k,TARGETS,30,OUT,'parallel_ten.json') for k in TARGETS}
    (OUT/'prices.json').write_text(json.dumps(data,indent=2)+'\n')
    cap = capacity(30,'L')
    band = [item['bounds'] for tag,item in data.items() if tag!='first']
    assert all(row['without'][-1]==capacity(39,'L')+1 for row in band)
    assert sorted(row['kanji'][-1] for row in band)==list(range(cap-6,cap+1))
    assert all(row['kanji'][-1]<=cap<row['byte'][-1] for row in band)
    print('Eight fixed inputs, five verified images per input. All seven prices attained.')
    print('An 8617-bit saving for 40-L to 30-L is sharp.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
