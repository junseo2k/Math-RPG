# 로컬 사이 프레임 f6·f7·f9·f10 (2026-11-23 사용자 승인 방법)
# f6 = f5 수정본 + 망토 끝 1px 늦게 내려옴 / f7·f9·f10 = f8 층(L1 몸·L2 후드·L3 자루·L4 망치·L5 팔)을 밑그림 좌표로 옮기고 팔을 다시 그림
from PIL import Image
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('local', exist_ok=True)
K = '../02_keypose/'
L = [Image.open(K + 'f8_layers/L%d.png' % i).convert('RGBA') for i in range(1, 6)]
idle = Image.open('../00_ref/south_neutral_approved.png').convert('RGBA'); ip = idle.load()
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
CAPE = {C(h) for h in ('291f31', '292749', '2e3463', '3a4375')}
MOON = C('c6b8ae'); SK, SH, D, E = C('c4866e'), C('96775e'), C('342026'), C('442d2c')
MOON_PTS = [(x - 24, y - 42) for y in range(42, 48) for x in range(22, 28) if ip[x, y] == MOON]
blank = lambda: Image.new('RGBA', (64, 64), (0, 0, 0, 0))


def moon(im, x0, y0):
    p = im.load()
    for dx, dy in MOON_PTS:
        if p[x0 + dx, y0 + dy] in CAPE:
            p[x0 + dx, y0 + dy] = MOON


body8 = blank(); body8.alpha_composite(L[0]); body8.alpha_composite(L[1]); moon(body8, 29, 44)


def shift_body(src, dy):
    """발(y51~) 고정, 몸 위쪽만 dy 이동. 올릴 때(dy<0)는 다리 아래 행을 그대로 두어 다리가 늘어남, 내릴 때는 50행을 버림"""
    s = src.load(); out = blank(); o = out.load()
    for y in range(64):
        if y >= 51 or (dy < 0 and y > 50 + dy):
            sy = y
        else:
            sy = y - dy
        if 0 <= sy < 64:
            for x in range(64): o[x, y] = s[x, sy]
    return out


def move(img, dx, dy):
    out = blank(); out.paste(img, (dx, dy)); return out


def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0)) or 1
    return [(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n)) for t in range(n + 1)]


def arm(p, sh, hd, side):
    """side=-1 화면 왼쪽 팔(바깥 어두운 선 왼쪽), +1 오른쪽 팔. 피부 2px(안쪽은 그늘색)"""
    for x, y in line(sh, hd):
        p[x, y] = SK; p[x + 1, y] = SH if side < 0 else SK
        p[x - 1 if side < 0 else x + 2, y] = D


def hand(p, x0, y0, w):
    for x in range(x0, x0 + w):
        p[x, y0] = SK; p[x, y0 + 1] = SK; p[x, y0 + 2] = D


def haft(p, pts):
    for i, (x, y) in enumerate(pts):
        p[x, y] = D; p[x + 1, y] = C('a89079') if i % 4 == 1 else E


def frame(dy, head_dx, head_dy, haft_pts, arms, hands):
    out = shift_body(body8, dy)
    hp = blank(); haft(hp.load(), haft_pts); out.alpha_composite(hp)
    out.alpha_composite(move(L[3], head_dx, head_dy))
    ap = blank(); p = ap.load()
    for sh, hd, side in arms: arm(p, sh, hd, side)
    for x0, y0, w in hands: hand(p, x0, y0, w)
    out.alpha_composite(ap)
    return out


# f7 빠른 내려치기: 몸 f8보다 2px 위(dy -2), 머리 중심 (36,44) = f8에서 (0,-8), 자루 y28~37, 손 A y32·B y35
f7 = frame(-2, 0, -8, [(35, y) for y in range(28, 38)],
           [((31, 32), (34, 35), -1), ((42, 32), (38, 32), 1)], [(35, 32, 3), (34, 35, 4)])
# f9 낮은 자세: f8에서 몸·팔만 1px 더 내림, 망치·발 고정
f9 = shift_body(body8, 1)
f9.alpha_composite(L[2]); f9.alpha_composite(L[3]); f9.alpha_composite(move(L[4], 0, 1))
# f10 거두기: 몸 dy -1, 머리 중심 (33,47) = (-3,-5), 자루는 머리 위(33,40)에서 끝(35,30)으로 비스듬히
f10 = frame(-1, -3, -5, [(33, y) for y in range(37, 41)] + [(34, y) for y in range(30, 37)],
            [((31, 33), (33, 39), -1), ((42, 33), (36, 36), 1)], [(33, 35, 4), (32, 38, 4)])
# f6 버티기: f5 수정본 + 망토 끝단(y44~) 1px 늦게 내려옴
f5 = Image.open(K + '03_fixed/key_f05_prep.png').convert('RGBA'); f6 = f5.copy(); p6 = f6.load(); p5 = f5.load()
for x in range(64):
    ys = [y for y in range(44, 62) if p5[x, y] in CAPE]
    if ys and p5[x, ys[-1] + 1][3] == 0:
        p6[x, ys[-1] + 1] = p5[x, ys[-1]]
for n, im in (('06', f6), ('07', f7), ('09', f9), ('10', f10)):
    im.save('local/f%s.png' % n); print(n, im.getbbox())
