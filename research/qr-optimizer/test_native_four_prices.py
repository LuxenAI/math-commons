"""Small checks of the packed windows, price budgets and offline selector."""
from base64 import b64decode
from contextlib import redirect_stdout
from csv import DictReader
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

import native_atlas
import native_cut_four
import native_middle_four
from optimize import capacity

ROOT = Path(__file__).resolve().parent


class Selector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.controls = []
        self.checked = []
        self.cards = []
        self.files = []
        self.images = []

    def handle_starttag(self,tag,attrs):
        attrs = dict(attrs)
        if tag=='input':
            assert attrs['type']=='radio' and attrs['name']=='pick'
            self.controls.append(attrs['id'])
            if 'checked' in attrs:
                self.checked.append(attrs['id'])
        if tag=='article':
            self.cards.append(attrs['class'])
        if tag=='img':
            self.images.append(b64decode(attrs['src'].split(',')[1],validate=True))
        if tag=='a':
            name = attrs['download']
            self.files.append((name,b64decode(attrs['href'].split(',')[1],validate=True)))


class FourPrices(TestCase):
    def test_coverage_budgets(self):
        with redirect_stdout(StringIO()):
            native_cut_four.budgets((1,2))
            native_middle_four.budgets()

    def test_all_starts(self):
        with native_atlas.DATA.open(encoding='ascii') as f:
            rows = list(DictReader(f))
        self.assertEqual(len(rows),160)
        self.assertEqual(sum(int(t['versions_saved'])>0 for t in rows),102)
        with redirect_stdout(StringIO()):
            source = native_atlas.load()
        for row in rows:
            level = row['level']
            v = int(row['aligned_version'])
            n,x,u,y,a = source[level,v]
            self.assertEqual([int(row[k]) for k in ('input_cells','aligned_bits','minimum_version',
                                                     'minimum_bits','versions_saved','spare_bits')],
                             [n,x,u,y,v-u,capacity(u,level)-y])
            self.assertEqual(row['area_saved_percent'],f'{100*float(a):.6f}')
        self.assertEqual(source['H',19][:4],(84,2506,18,2504))
        self.assertEqual(capacity(18,'H'),2504)

    def test_selector(self):
        page = native_atlas.PAGE.read_text(encoding='utf8')
        a = Selector()
        a.feed(page)
        ids = [f'{e}-{v}' for e in 'LMQH' for v in range(1,41)]
        self.assertEqual(a.checked,['L-26'])
        self.assertEqual(a.controls,ids)
        self.assertEqual(a.cards,['pick-'+k for k in ids])
        for k in ids:
            self.assertIn('main:has(#'+k+':checked) .pick-'+k+'{display:grid}',page)
        self.assertEqual(len(a.files),481)
        files = dict(a.files)
        self.assertEqual(len(files),481)
        self.assertEqual(files.pop(native_atlas.DATA.name),native_atlas.DATA.read_bytes())
        with ZipFile(native_atlas.ARCHIVE) as z:
            expected = {n:z.read(n) for n in z.namelist() if n.endswith(('.png','.txt'))}
            self.assertEqual(files,expected)
        self.assertEqual(a.images,[blob for name,blob in a.files if name.endswith('.png')])
        self.assertEqual(len(a.images),320)

    def test_exact_key_packing(self):
        with TemporaryDirectory() as tmp:
            exe = Path(tmp)/'packing'
            for flag,bits in [([],23),(['-DMIDDLE_FOUR'],24)]:
                check_output(['g++','-std=c++17','-O2',*flag,ROOT/'native_packing.cpp','-o',exe])
                log = check_output([exe],text=True)
                self.assertIn(f'Checked {bits}-bit groups',log)
