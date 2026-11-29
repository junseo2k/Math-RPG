# 11/24 사용자: 망치 머리 = 어두운 회색(B안), 망치 문양 없음, 초승달은 망토 가운데로(물 흡수 때 채워지는 표현용). 남쪽은 숨김 유지.
# 흐르는 현실 4방향 정지 후보. 승인 원본(05_hammer_idle_4dir/02_final)은 그대로 두고 여기 02_candidate/에 씀.
# 남쪽 = 12_shared_hammer_s의 회색 머리 정지 후보(초승달 없음). 동·서·북 = 회색 머리 + 기존 망토 초승달 지움 + 망토 가운데에 새 초승달.
import os, sys
from collections import Counter
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('02_candidate', exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', '12_shared_hammer_s')); import blue_head as BH
C = BH.C
SRC = '../05_hammer_idle_4dir/02_final/boss_servant19_hammer_idle_%s.png'
CAPE = {C(h) for h in ('291f31', '292749', '2e3463', '3a4375')}
MOON = C('c6b8ae')
# 망토 초승달 5×7 (두께 2px, 오른쪽이 열린 C). 나중에 물 흡수 때 이 모양 안을 채워 가는 표현을 얹음
SHAPE = ['..###', '.##..', '##...', '##...', '##...', '.##..', '..###']
# 11/24 사용자 '방향별로 크기가 다 비슷함' → 북쪽은 망토 등판 전체가 보여 크게(7×9), 동·서는 망토를 옆에서 비스듬히 봐서 가로가 눌린 좁은 모양(3×7)
SHAPES = {
    'north': ['...####', '..##...', '.##....', '##.....', '##.....', '##.....', '.##....', '..##...', '...####'],
    'east': ['.##', '##.', '#..', '#..', '#..', '##.', '.##'],
    'west': ['.##', '##.', '#..', '#..', '#..', '##.', '.##'],
}
BOX = {'east': (38, 56), 'west': (16, 33), 'north': (14, 52)}


def grey_head(im, x0, x1):
    p = im.load(); rows = []; st = False
    for y in range(40):
        xs = [x for x in range(x0, x1) if p[x, y][3] and p[x, y][:3] in BH.MAP]
        if len(xs) >= 4: rows.append((y, xs)); st = True
        elif st and len(xs) <= 2: break
        elif st: rows.append((y, xs))
    for y, xs in rows:
        for x in xs: p[x, y] = BH.MAP[p[x, y][:3]] + (255,)
    # 머리 밝은 테두리(회백색 c6b8ae)도 회색 머리의 가장 밝은 색으로 — 망토 초승달과 헷갈리지 않게
    if rows:
        lo, hi = min(min(xs) for _, xs in rows if xs) - 1, max(max(xs) for _, xs in rows if xs) + 1
        for y in range(rows[0][0] - 2, rows[-1][0] + 1):
            for x in range(lo, hi + 1):
                if p[x, y][3] and p[x, y][:3] == MOON: p[x, y] = BH.GREYS[3] + (255,)
    return rows


def remove_cape_moon(im):
    """망토 위 기존 초승달(회백색 중 이웃에 망토색이 있는 것)을 주변 망토색 다수결로 메움"""
    p = im.load()
    todo = {(x, y) for y in range(64) for x in range(64) if p[x, y][3] and p[x, y][:3] == MOON
            and any(p[x + dx, y + dy][:3] in CAPE and p[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < 64 and 0 <= y + dy < 64)}
    # 붙어 있는 회백색까지 넓힘(초승달 한 덩어리)
    grow = True
    while grow:
        grow = False
        for x, y in list(todo):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                q = (x + dx, y + dy)
                if 0 <= q[0] < 64 and 0 <= q[1] < 64 and q not in todo and p[q][3] and p[q][:3] == MOON: todo.add(q); grow = True
    n = len(todo)
    while todo:
        done = set()
        for x, y in todo:
            nb = [p[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
                  if (x + dx, y + dy) not in todo and p[x + dx, y + dy][3] and p[x + dx, y + dy][:3] in CAPE]
            if nb: p[x, y] = Counter(nb).most_common(1)[0][0]; done.add((x, y))
        if not done: break
        todo -= done
    return n


def cape_center(im):
    p = im.load(); pts = [(x, y) for y in range(64) for x in range(64) if p[x, y][3] and p[x, y][:3] in CAPE]
    return round(sum(x for x, y in pts) / len(pts)), round(sum(y for x, y in pts) / len(pts))


def draw_moon(im, cx, cy, shape):
    p = im.load(); n = 0
    for j, row in enumerate(shape):
        for i, ch in enumerate(row):
            x, y = cx - len(row) // 2 + i, cy - len(shape) // 2 + j
            if ch == '#' and p[x, y][3] and p[x, y][:3] in CAPE: p[x, y] = MOON + (255,); n += 1
    return n


out = {}
out['south'] = Image.open('../12_shared_hammer_s/05_blue_hammer/idle_south_greyhead.png').convert('RGBA')
for d in ('east', 'west', 'north'):
    im = Image.open(SRC % d).convert('RGBA')
    rows = grey_head(im, *BOX[d]); rm = remove_cape_moon(im); cx, cy = cape_center(im); n = draw_moon(im, cx, cy, SHAPES[d])
    print(d, 'head rows', len(rows), 'old moon removed', rm, 'cape center', (cx, cy), 'moon px', n)
    out[d] = im
for d, im in out.items(): im.save('02_candidate/boss_servant19_hammer_idle_%s.png' % d)
S = 6; W = 64 * S; order = ('east', 'north', 'west', 'south')
sheet = Image.new('RGBA', (W * 4, (W + 20) * 2), (96, 90, 84, 255)); dr = ImageDraw.Draw(sheet)
for i, d in enumerate(order):
    for r, im in enumerate((Image.open(SRC % d).convert('RGBA'), out[d])):
        bg = Image.new('RGBA', (64, 64), (96, 90, 84, 255)); bg.alpha_composite(im)
        sheet.paste(bg.resize((W, W), Image.NEAREST), (i * W, r * (W + 20) + 20)); dr.text((i * W + 4, r * (W + 20) + 4), ('before ' if r == 0 else 'after ') + d, fill='yellow')
sheet.save('compare_ENWS_x6.png')
allc = set()
for im in out.values(): allc |= {q[:3] for q in im.get_flattened_data() if q[3]}
print('4dir colors', len(allc))
