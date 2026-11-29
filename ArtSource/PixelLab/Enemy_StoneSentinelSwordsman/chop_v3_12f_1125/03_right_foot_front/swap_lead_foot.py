# 오른발을 앞으로: 다리가 벌어진 프레임에서 한쪽 다리는 2px 늘려 아래(앞)로, 다른 쪽은 줄여 위(뒤)로.
# east: 뒤(화면 왼쪽) 다리 = 위로 4 -> 앞다리 발이 아래, 가까운 쪽(오른발)이 앞
# south: 화면 왼쪽 다리(캐릭터 오른발) = 아래로 2, 화면 오른쪽 다리 = 위로 1
import sys, os
from PIL import Image
A = sys.argv[1]; OUT = sys.argv[2]
BRIGHT = 124 + 144 + 172  # 검날 밝은색 합

def sword_mask(px):
    m = set()
    for y in range(56):
        for x in range(56):
            p = px[x, y]
            if p[3] and sum(p[:3]) >= BRIGHT: m.add((x, y))
    # 검날 가장자리색을 두 겹까지 넓혀 검 전체를 고정
    for _ in range(2):
        edge = set()
        for (x, y) in m:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if 0 <= q[0] < 56 and 0 <= q[1] < 56 and px[q][3] and px[q][:3] == (91, 111, 138): edge.add(q)
        m |= edge
    return m

def runs_at(px, mask, y):
    xs = [x for x in range(56) if px[x, y][3] and (x, y) not in mask]
    if not xs: return []
    runs = []; s = xs[0]; prev = xs[0]
    for x in xs[1:]:
        if x != prev + 1: runs.append((s, prev)); s = x
        prev = x
    runs.append((s, prev)); return runs

def crotch(px, mask):
    # 발끝에서 위로 올라가며 두 다리 사이 틈이 이어지는 가장 높은 줄
    bottom = max(y for y in range(56) for x in range(56) if px[x, y][3] and (x, y) not in mask)
    split = None; top = None
    for y in range(bottom, 30, -1):
        r = runs_at(px, mask, y)
        if split is None:
            if len(r) >= 2 and r[-1][0] - r[0][1] >= 2: split = (r[0][1] + r[-1][0]) // 2
            continue
        if any(a <= split <= b for a, b in r): break
        top = y
    if split is None or top is None or bottom - top < 3: return None
    return top, split

def move(src, dst, mask, y0, side, split, dy):
    sp = src.load(); dp = dst.load()
    xs = range(0, split) if side == 'L' else range(split + 1, 56)
    pts = [(x, y) for y in range(y0, 56) for x in xs if sp[x, y][3] and (x, y) not in mask]
    for (x, y) in pts: dp[x, y] = (0, 0, 0, 0)
    for (x, y) in pts:
        if dy > 0:   # 늘리기: y0 줄을 dy번 복제
            ny = y + dy
            if y == y0:
                for k in range(dy + 1): dp[x, y + k] = sp[x, y]
            if ny < 56: dp[x, ny] = sp[x, y]
        else:        # 줄이기: y0+1 .. y0-dy 줄을 버림
            if y == y0: dp[x, y] = sp[x, y]
            elif y > y0 - dy: dp[x, y + dy] = sp[x, y]
    for (x, y) in mask: dp[x, y] = sp[x, y]  # 검은 위에 다시

# 타격(앞발 착지)부터 끝까지만 수정. 엉덩이 줄·좌우 경계는 방향마다 고정
# east: 앞다리는 검날과 겹쳐 그대로 두고, 뒷다리만 4px 올려 앞발이 더 가깝게(아래) 보이게
plan = {'east': ((('L', -4),), range(7, 13), (38, 25)),
        'south': ((('L', 2), ('R', -1)), range(5, 13), (38, 27))}
for d, (ops, frames, fixed) in plan.items():
    os.makedirs(f'{OUT}/{d}', exist_ok=True)
    for i in range(13):
        im = Image.open(f'{A}/{d}/{i}.png').convert('RGBA'); px = im.load()
        mask = sword_mask(px); c = fixed if i in frames else None
        out = im.copy()
        if c:
            y0, split = c
            for side, dy in ops:
                cur = out.copy(); move(cur, out, mask, y0, side, split, dy)
        print(d, i, 'crotch', c)
        out.save(f'{OUT}/{d}/{i}.png')
