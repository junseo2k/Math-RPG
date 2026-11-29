# 후보 c_03을 64x64 캔버스에 정수 이동으로 붙인다(확대·축소 없음).
# A = 생성 그대로, B = 바깥 1px 어두운 테두리를 안쪽 이웃 색으로 바꿈(실루엣 유지, 새 색 없음).
import sys
from collections import Counter
from PIL import Image

SRC, OUT = '01_raw/c_03.png', '02_final'
DARK = 0x45
KEEP_SRC = (15, 15, 18, 20)  # 원본(52px) 좌표 x0,y0,x1,y1 = 64 캔버스 x25~27, y24~27 (A 배치 기준 +10,+8)  # 테두리로 보는 밝기 상한(R,G,B 최대값)

def place(im):
    x0, y0, x1, y1 = im.getbbox()
    w = x1 - x0
    dx = (32 - w // 2) - x0      # 피벗 열 32 = 대상 가운데 열
    dy = 56 - y1                 # 대상 마지막 행 = 55 (피벗 y=56은 그 아래 경계)
    c = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    c.paste(im, (dx, dy))
    return c

def no_outline(im):
    im = im.copy(); p = im.load(); w, h = im.size
    solid = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y][3]
    edge = [(x, y) for y in range(h) for x in range(w) if p[x, y][3]
            and any(not solid(x+dx, y+dy) for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))
            and max(p[x, y][:3]) <= DARK]
    es = set(edge); changed = 0
    for x, y in edge:
        nb = Counter(p[x+dx, y+dy] for dx in (-1,0,1) for dy in (-1,0,1)
                     if (dx or dy) and solid(x+dx, y+dy) and (x+dx, y+dy) not in es
                     and max(p[x+dx, y+dy][:3]) > DARK)
        if nb: p[x, y] = nb.most_common(1)[0][0]; changed += 1
    return im, changed, len(edge)

def delete_outline(im):
    # 바깥 어두운 1px를 투명으로 지움. 안쪽 검정 음영은 건드리지 않음. place()가 bbox로 피벗을 다시 맞춤.
    im = im.copy(); p = im.load(); w, h = im.size
    solid = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y][3]
    edge = [(x, y) for y in range(h) for x in range(w) if p[x, y][3] and max(p[x, y][:3]) <= DARK
            and any(not solid(x+dx, y+dy) for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))]
    keep = KEEP_SRC  # 자루 목: 전부 어두운 1~2px 물체라 지우면 망치 머리가 뜸(11/23)
    for x, y in edge:
        if not (keep[0] <= x < keep[2] and keep[1] <= y < keep[3]): p[x, y] = (0, 0, 0, 0)
    return im

src = Image.open(SRC).convert('RGBA')
import os; os.makedirs(OUT, exist_ok=True)
place(src).save('01_raw/history/boss_servant19_hammer_idle_s_A.png')  # A: 생성 그대로
c = delete_outline(src); place(c).save(f'{OUT}/boss_servant19_hammer_idle_s.png')  # 11/23 사용자: A에서 외곽선만 지움(C)
b, n, tot = no_outline(src); place(b).save('01_raw/history/boss_servant19_hammer_idle_s_B.png')  # 탈락안
print('B: edge dark', tot, 'recolored', n)
