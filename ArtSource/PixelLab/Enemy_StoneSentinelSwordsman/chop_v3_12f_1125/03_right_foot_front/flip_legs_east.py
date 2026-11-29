# 동쪽 오른발 앞: 넓게 선 f7~f12에서 엉덩이(Y0) 아래 다리를 좌우로 맞바꿈.
# 밝은 가까운 다리(오른발)가 앞(화면 오른쪽), 어두운 먼 다리(왼발)가 뒤로 감. 검날 픽셀은 제자리 유지.
import sys
from PIL import Image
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

SRC, OUT, Y0 = '../02_approved/east', 'east', 38
for i in range(13):
    im = Image.open(f'{SRC}/{i}.png').convert('RGBA')
    if i >= 7:
        px = im.load(); m = sword_mask(px)
        xs = [x for y in range(Y0, 56) for x in range(56) if px[x, y][3] and (x, y) not in m]
        c = min(xs) + max(xs)  # 다리 전체 폭의 가운데를 축으로 뒤집음
        out = im.copy(); o = out.load()
        for y in range(Y0, 56):
            for x in range(56):
                if (x, y) not in m: o[x, y] = (0, 0, 0, 0)
        for y in range(Y0, 56):
            for x in range(56):
                if px[x, y][3] and (x, y) not in m and (c - x, y) not in m: o[c - x, y] = px[x, y]
        im = out
    im.save(f'{OUT}/{i}.png')
