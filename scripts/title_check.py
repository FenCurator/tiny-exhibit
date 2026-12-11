#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""標題句型檢查：看句尾骨架，不看助詞。

用法：
    python3 scripts/title_check.py            # 看最近 12 張與統計
    python3 scripts/title_check.py "新標題"    # 額外比對一個候選標題

存在的理由：2026-12-12 實測 93 張明信片有 61 張（66%）以「…的人」結尾，
9/17–11/24 連續 40 張同一個句尾。「把…的人」換成「替…的人」只是換助詞，
骨架沒換，讀起來就是同質。這支腳本量的是句尾形式。
"""
import json
import pathlib
import re
import sys
import collections

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'postcards.json'

FORMS = [
    ('名詞短語：…的人', lambda t: t.endswith('的人')),
    ('名詞短語：…者', lambda t: t.endswith('者')),
    ('疑問句', lambda t: t.endswith('？') or t.endswith('?')),
    ('陳述句（句號）', lambda t: t.endswith('。')),
    ('引號／對話', lambda t: t.startswith('「') or t.startswith('“')),
    ('第二人稱', lambda t: t.startswith('你')),
    ('數字／時間開頭', lambda t: bool(re.match(r'^[0-9０-９一二三四五六七八九十百]+', t))),
    ('逗號分句', lambda t: '，' in t or '，' in t),
]


def form_of(title):
    for name, test in FORMS:
        if test(title):
            return name
    return '短語／其他'


def zh_title(raw):
    return raw.split(' · ')[0].split('｜')[0].strip()


def main():
    cards = json.loads(DATA.read_text(encoding='utf-8'))
    rows = sorted(
        (c['date'], zh_title(c['title']))
        for c in cards
        if re.match(r'^\d{4}\.\d{2}\.\d{2}$', c.get('date', ''))
    )
    n = len(rows)

    counter = collections.Counter(form_of(t) for _, t in rows)
    print(f'共 {n} 張明信片\n')
    print('句尾形式分布：')
    for name, cnt in counter.most_common():
        print(f'  {cnt:3}  ({cnt / n * 100:3.0f}%)  {name}')

    # 最長連續同形式
    seq = [form_of(t) for _, t in rows]
    best = (0, 0, 0)
    i = 0
    while i < len(seq):
        j = i
        while j + 1 < len(seq) and seq[j + 1] == seq[i]:
            j += 1
        if j - i + 1 > best[0]:
            best = (j - i + 1, i, j)
        i = j + 1
    if best[0] >= 3:
        print(f'\n最長連續同形式：{best[0]} 張（{rows[best[1]][0]} → {rows[best[2]][0]}，{seq[best[1]]}）')

    print('\n最近 12 張：')
    for date, title in rows[-12:]:
        print(f'  {date}  {form_of(title):22}  {title[:44]}')

    print('\n連續檢查（規則：不得連續 2 張同形式）：')
    last_forms = [form_of(t) for _, t in rows[-2:]]
    print(f'  最近兩張形式：{last_forms}')

    if len(sys.argv) > 1:
        cand = sys.argv[1].strip()
        f = form_of(cand)
        print(f'\n候選標題：「{cand}」')
        print(f'  形式：{f}')
        if last_forms and f == last_forms[-1]:
            print(f'  ✗ 與上一張同形式（{last_forms[-1]}）→ 依規則要換句型，或在 log 寫明為何非這樣不可')
        else:
            print('  ✓ 與上一張不同形式')
        return 0 if (not last_forms or f != last_forms[-1]) else 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
