"""Validate all controls and embedded downloads in the strict price selector."""
from base64 import b64decode
from contextlib import redirect_stdout
from html.parser import HTMLParser
from io import StringIO
from unittest import TestCase
from zipfile import ZipFile

from native_atlas import proof_line
from native_strict_atlas import ARCHIVE,DATA,PAGE,load,table


class Selector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.keys = []
        self.images = []
        self.files = {}
        self.checked = []

    def handle_starttag(self,tag,attrs):
        row = dict(attrs)
        if tag=='input':
            self.keys.append(row['id'])
            if 'checked' in row:
                self.checked.append(row['id'])
        if tag=='img':
            self.images.append(row['src'])
        if tag=='a':
            name = row['download']
            assert name not in self.files
            self.files[name] = row['href']


class StrictAtlas(TestCase):
    def test_controls(self):
        page = PAGE.read_text(encoding='utf8')
        doc = Selector()
        doc.feed(page)
        self.assertEqual(doc.checked,['M-29'])
        self.assertEqual(doc.keys,[f'{e}-{v}' for e in 'LMQH' for v in range(1,41)])
        self.assertEqual(doc.images,[v for k,v in doc.files.items() if k.endswith('.png')])
        self.assertEqual((len(doc.images),len(doc.files)),(320,481))
        with ZipFile(ARCHIVE) as z:
            for name,blob in doc.files.items():
                data = b64decode(blob.split(',',1)[1],validate=True)
                self.assertEqual(data,DATA.read_bytes() if name==DATA.name else z.read(name))
        with redirect_stdout(StringIO()):
            rows,limits = load()
        prices = table('native-strict-prices')
        for (e,v),(n,x,u,y,area) in rows.items():
            a,low = limits[e,v]
            r = prices[e,v]
            self.assertEqual(int(r['unrestricted_version_floor']),a)
            self.assertEqual(r['unrestricted_bit_floor_if_version_settled'],str(low or ''))
            state,summary = proof_line(a,u,low,y,e)
            self.assertIn(f'title="{summary}"><input type="radio" name="pick" id="{e}-{v}"',page)
            self.assertIn(f'main:has(#{e}-{v}:checked) .pick-{e}-{v}'+'{display:grid}',page)
        self.assertEqual(sum(limits[k][0]==r[2] for k,r in rows.items()),74)
        self.assertEqual(sum(limits[k][1]==r[3] for k,r in rows.items()),58)
