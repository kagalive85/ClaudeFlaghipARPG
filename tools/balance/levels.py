#!/usr/bin/env python3
"""How far the hero has grown at every stage of the tale, for somebody who follows the story, somebody curious, and somebody who leaves no stone unturned.
Counts every encounter, chest, stone, rite and errand in the finished world.   python3 tools/balance/levels.py"""
import json, re, sys, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src = open('src/actors/bestiary.gd').read(); xp = {}
for m in re.finditer(r'^\t"(\w+)": \{name = "([^"]+)"(.*)$', src, re.M):
    a = re.search(r'\bxp = (\d+)', m.group(3)); xp[m.group(1)] = int(a.group(1)) if a else 10
S = open('src/core/skills.gd').read(); K, E = map(float, re.search(r'return int\(([\d.]+) \* pow\(l, ([\d.]+)\)\)', S).groups())
Q = open('src/story/quests.gd').read(); g = lambda pat, d: float((re.search(pat, Q) or [0, d])[1])
STEP, DONE = g(r'const STEP_XP := ([\d.]+)', 0.0), g(r'const DONE_XP := ([\d.]+)', 0.0)
need = lambda l: int(K * l ** E)
R = {r: json.load(open(f'assets/world/{r}/region.json')) for r in os.listdir('assets/world') if os.path.exists(f'assets/world/{r}/region.json')}
BASE = {m[0]: int(m[1]) for m in re.findall(r'"(\w+)": \{title = .*?base = (\d+)', open('src/main.gd').read())}
HOURS = ('waiting', 'overbloom', 'glassnoon', 'gallery', 'cradle', 'mirrors')

class Hero:
    def __init__(s, frac, side): s.l = 1; s.x = 0.0; s.f = frac; s.side = side; s.k = 0; s.cat = {}
    def gain(s, n, why):
        s.cat[why] = s.cat.get(why, 0) + n / need(s.l); s.x += n
        while s.l < 30 and s.x >= need(s.l): s.x -= need(s.l); s.l += 1
    def some(s, share=None): s.k += 1; return (s.k * 0.6180339) % 1.0 < (s.f if share is None else share)
    def lv(s, r, base, hours):
        l = base + (4 * max(0, hours - 1) if r in HOURS else 0); return min(l, s.l + 2)
    def region(s, r, hours, bosses=(), steps=0, quests=0, story=()):
        D = R[r]
        for z in D.get('zones', []):
            if z.get('tier') != 'story' and not s.some(): continue
            lv = s.lv(r, z['lv'], hours)
            for k in z['foes']: s.gain(xp.get(k, 10) * (1 + 0.13 * (lv - 1)), 'foes')
            if len(z['foes']) >= 3: s.gain(need(s.l) * 0.05, 'cleared')
        for it in D.get('items', []):
            m = (it.get('m') or it.get('model') or it.get('k') or '').split('/')[-1]
            if m not in ('chest', 'dig', 'whisperstone', 'lore', 'lucan_letter') or not s.some(): continue
            s.gain({'chest': 8.0 * it.get('loot', 1) * (1 + s.l * 0.2), 'dig': 12 + 5 * s.l, 'whisperstone': need(s.l) * 0.06, 'lore': 15 + 4 * s.l, 'lucan_letter': 120}[m], m)
        for b in bosses: s.gain(xp[b] * (1 + 0.13 * (s.lv(r, story[0] if story else 10, hours) - 1)), 'bosses')
        due = max(s.l, BASE[r] + 1 + (4 * max(0, hours - 1) if r in HOURS else 0))
        for _ in range(steps): s.gain(need(due) * STEP, 'story')
        for _ in range(quests): s.gain(need(due) * DONE, 'story')
    def extras(s, n, rites, sanct):
        for _ in range(round(n * s.side)): s.gain(need(s.l) * 0.28, 'errands')
        for _ in range(round(rites * s.f)): s.gain(need(s.l) * 0.20, 'rites')
        for _ in range(round(sanct * s.f)): s.gain(need(s.l) * 0.15, 'sanctuary')

for name, f, side in (('follows the story', 0.35, 0.0), ('curious', 0.7, 0.5), ('no stone unturned', 1.0, 1.0)):
    h = Hero(f, side); row = []
    h.gain(6 * 6 + 60, 'foes'); h.gain(13 * 14 * 1.13, 'foes')
    for _ in range(9): h.gain(need(h.l) * STEP, 'story')
    row.append(('shore', h.l))
    h.region('amberwold', 0, steps=5, quests=1); h.extras(3, 3, 2); row.append(('Oak', h.l)); h.region('hollow_oak', 0, ['hern'], 4, 1, [6]); row.append(('Amberwold', h.l))
    if side: h.region('barrow', 0)
    for i, (a, b, c, sp) in enumerate((('waiting', 'gallery', 'orrin', 'old_rime'), ('overbloom', 'cradle', 'maelis', 'firstborn'), ('glassnoon', 'mirrors', 'halcyon', 'glass_colossus'))):
        h.region(a, i + 1, [sp] if side >= 0.5 else [], 5); h.extras(2, 3, 2); row.append((f'Hour {i+1} king', h.l)); h.region(b, i + 1, [c], 4, 1, [12]); row.append((f'Hour {i+1}', h.l))
    h.region('evergold', 0, ['lucan'], 5, 0, [21]); h.extras(1, 2, 0); row.append(('the Queen', h.l))
    print(f'{name:20s}', '  '.join(f'{a} {b}' for a, b in row)); print(' ' * 20, 'levels earned by', {k: round(v, 1) for k, v in sorted(h.cat.items(), key=lambda q: -q[1])})
