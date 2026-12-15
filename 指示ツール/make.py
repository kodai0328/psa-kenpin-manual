# -*- coding: utf-8 -*-
# AI が判断に迷っている写真を1枚ずつ出して、人が指で丸を描いて答える画面(index.html)を作る。
# 使い方: python 指示ツール/make.py  → 指示ツール/index.html ができる。
# 出す写真: (1) 傷の位置が分かっていない大きい写真 (2) 赤枠を付けたが人に確かめていない写真
#           (3) 指示ツール/質問.json に AI が足した質問 [{"id": "q1", "写真": "素材/…/x.jpg", "質問": "…"}]
import os, sys, io, json, base64
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); os.environ.setdefault('PUBLIC', '1')
import build
from PIL import Image, ImageOps

def b64(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB'); im.thumbnail((1100, 1100))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=72)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode(), im.size

CONFIRMED = set(getattr(build, 'MARK_OK', ())) | {'IMG_8844'}
items = []
for e in build.EX:
    d, judge = e[0], e[1]
    if d not in build.DON: continue
    n = build.NEWNO[d]
    for m in build.DON[d][2]:
        if m in CONFIRMED: continue
        hi = os.path.join(build.SRC, '_高解像度', m + '.jpg')
        path = hi if os.path.exists(hi) else os.path.join(build.SRC, d, m + '.jpg')
        src, (w, h) = b64(path)
        it = {'id': m, 'title': f'例{n}(当時 {judge})', 'hint': d.replace('_', ' '), 'img': src, 'w': w, 'h': h}
        if m in build.MARK:
            it['q'] = '青い枠が AI の付けた位置です。合っていれば「合ってる」。違えば正しい場所に丸を描いてください。'; it['box'] = list(build.MARK[m])
        else:
            it['q'] = '傷のある場所に丸を描いてください。'
        items.append(it)
for q in json.load(open(os.path.join(HERE, '質問.json'), encoding='utf-8')):
    src, (w, h) = b64(os.path.join(ROOT, q['写真']))
    items.append({'id': q['id'], 'title': q.get('題', '質問'), 'hint': '', 'img': src, 'w': w, 'h': h, 'q': q['質問']})
tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
out = tpl.replace('/*ITEMS*/[]', json.dumps(items, ensure_ascii=False).replace('<', '\\u003c'))
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(out)
print('items', len(items), 'bytes', len(out.encode('utf-8')))
