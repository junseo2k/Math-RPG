# 생성 사이 프레임 f2·f3·f4·f11 공통 오류 수정 (2026-11-23). 원본 raw_t1/ 유지, 결과 fixed/
# 1) 후드 안 얼굴 → 승인처럼 어두운 안쪽(161218). 망토 청색·손·자루는 그대로
# 2) 망치 머리 → 승인 정지 머리. 3) 자루 색 → 승인 색(342026/442d2c). 4) 망토 초승달
from PIL import Image
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('fixed', exist_ok=True)
idle = Image.open('../00_ref/south_neutral_approved.png').convert('RGBA')
ip = idle.load()
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
CAPE = {C(h) for h in ('291f31', '292749', '2e3463', '3a4375')}
MOON = C('c6b8ae'); DARK = C('161218'); D = C('342026'); E = C('442d2c'); H = C('7e5744')
MOON_PTS = [(x - 24, y - 42) for y in range(42, 48) for x in range(22, 28) if ip[x, y] == MOON]
HEAD8 = idle.crop((24, 17, 32, 25))     # 돌기 포함 8×8
HEAD6 = idle.crop((24, 18, 32, 24))     # 앞면 6행 (머리 위 자세, 쐐기는 카메라 쪽)


def clear(p, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p[x, y] = (0, 0, 0, 0)


def hood(p, x0, y0, x1, y1, keep=()):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if p[x, y][3] and p[x, y] not in CAPE and (x, y) not in keep:
                p[x, y] = DARK


def haft(p, xl, xr, y0, y1):
    for y in range(y0, y1 + 1):
        if p[xl, y][3] and p[xl, y] not in CAPE: p[xl, y] = D
        if p[xr, y][3] and p[xr, y] not in CAPE: p[xr, y] = E


def moon(im):
    p = im.load()
    xs = [x for y in range(41, 47) for x in range(64) if p[x, y] in CAPE]
    x0 = min(xs); n = 0
    for dx, dy in MOON_PTS:
        if p[x0 + dx, 41 + dy] in CAPE:
            p[x0 + dx, 41 + dy] = MOON; n += 1
    return x0, n


def fix(n, f):
    im = Image.open('raw_t1/gen_f%s.png' % n).convert('RGBA'); p = im.load()
    f(im, p)
    print(n, 'moon at x', *moon(im))
    im.save('fixed/f%s.png' % n)


def f02(im, p):
    hood(p, 34, 20, 41, 26)
    clear(p, 26, 8, 33, 16); im.alpha_composite(HEAD8, (26, 9))
    haft(p, 30, 31, 17, 42)


def f03(im, p):
    hood(p, 36, 19, 40, 26)
    clear(p, 30, 6, 37, 11); im.alpha_composite(HEAD6, (30, 6))
    for y in range(12, 16):                       # 머리 밑 밝은 목 → 자루 색
        for x in range(32, 36):
            if p[x, y][3]: p[x, y] = E if x >= 34 else D
    haft(p, 34, 35, 16, 33)


def f04(im, p):
    hood(p, 39, 19, 41, 25); p[37, 19] = DARK
    clear(p, 32, 4, 39, 9); im.alpha_composite(HEAD6, (32, 4))
    for y in range(10, 14):
        for x in range(34, 38):
            if p[x, y][3]: p[x, y] = E if x >= 36 else D
    haft(p, 35, 36, 14, 19)


def f11(im, p):
    hood(p, 34, 21, 41, 27)
    clear(p, 14, 30, 24, 37)
    im.alpha_composite(HEAD8.rotate(90), (17, 30))  # 옆으로 누운 머리, 돌기(쐐기)는 왼쪽
    for y in range(34, 38):
        for x in range(25, 36):
            if p[x, y] == H:
                p[x, y] = E if y <= 35 else D


for n, f in (('02', f02), ('03', f03), ('04', f04), ('11', f11)):
    fix(n, f)
