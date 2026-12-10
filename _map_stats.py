# -*- coding: utf-8 -*-
import io, re, collections
t = io.open('知识点地图.md', encoding='utf-8').read()
rows = re.findall(r'^\|\s*(A\d+-\d+)\s*\|\s*([^|]+?)\s*\|\s*(P\d+)\s*\|\s*([^|]*?)\s*\|\s*$', t, re.M)
print('总知识点', len(rows))
c = collections.Counter(x[0].split('-')[0] for x in rows)
for p in sorted(c, key=lambda k: int(k[1:])):
    print(' ', p, c[p], '关')
print()
print('--- A2 全段 ---')
for x in rows:
    if x[0].startswith('A2'):
        print(' ', x[0], x[1], x[2])
print()
for pre in ('A3','A4','A5','A6'):
    print('---', pre, '---')
    for x in rows:
        if x[0].startswith(pre+'-'):
            print(' ', x[0], x[1], x[2], '|', x[3][:40])
