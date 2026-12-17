"""Validate the radio controls and every embedded image and download."""
from base64 import b64decode
from csv import DictReader
from html.parser import HTMLParser
from unittest import TestCase
from zipfile import ZipFile

from native_length_atlas import PAGE,DATA,ARCHIVES


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.selected = []
        self.menus = set()
        self.downloads = {}
        self.images = []

    def handle_starttag(self,tag,attrs):
        row = dict(attrs)
        if tag=='input':
            self.menus.add(row['id'])
            if 'checked' in row:
                self.selected.append(row['id'])
        if tag=='a':
            self.downloads[row['download']] = b64decode(row['href'].split(',')[1])
        if tag=='img':
            self.images.append(b64decode(row['src'].split(',')[1]))


class LengthAtlas(TestCase):
    def test_all_pairs(self):
        doc = PAGE.read_text(encoding='utf8')
        view = Links()
        view.feed(doc)
        self.assertEqual(view.selected,['L-40'])
        with DATA.open(encoding='ascii') as f:
            keys = {r['level']+'-'+r['aligned_version'] for r in DictReader(f)}
        self.assertEqual(view.menus,keys)
        self.assertEqual(len(keys),97)
        self.assertEqual(view.downloads.pop(DATA.name),DATA.read_bytes())
        images = []
        for kind,path in zip(('bits','short'),ARCHIVES):
            with ZipFile(path) as z:
                for key in keys:
                    self.assertIn(f'main:has(#{key}:checked) .p-{key}'+'{display:block}',doc)
                    self.assertIn(f'<section class="p-{key}">',doc)
                    for ending in ['.txt','-aligned.png','-best.png']:
                        name = key+ending
                        data = z.read(name)
                        self.assertEqual(view.downloads.pop(kind+'-'+name),data)
                        if name.endswith('.png'):
                            images.append(data)
        self.assertEqual(view.downloads,{})
        self.assertEqual(len(images),388)
        self.assertCountEqual(view.images,images)
