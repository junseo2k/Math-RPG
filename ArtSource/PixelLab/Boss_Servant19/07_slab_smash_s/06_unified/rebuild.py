# 13장을 "같은 몸(승인 정지 옷)" + 프레임별 망치·팔로 다시 조립 (2026-11-23 사용자: 승인 정지 옷으로 통일)
# 몸 = idle_body_clean.png 를 프레임별 dy만큼(발 y51~ 고정) 이동. 망치 머리는 승인 정지 머리, 자루·팔·손은 같은 규칙으로 그림.
# 망치·손 위치는 승인된 핵심 자세와 생성 사이 프레임의 위치를 그대로 씀. f1·f13은 승인 정지 그대로.
from PIL import Image
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('frames', exist_ok=True)
R = '../'
idle = Image.open(R + '00_ref/south_neutral_approved.png').convert('RGBA')
body = Image.open('idle_body_clean.png').convert('RGBA')
rmask = Image.open('idle_body_clean_removed_mask.png')
L4 = Image.open(R + '02_keypose/f8_layers/L4.png').convert('RGBA')      # f8 망치 머리(윗면·앞면·쐐기)
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
CAPE = {C(h) for h in ('291f31', '292749', '2e3463', '3a4375')}
SK, SH, D, E, WR = C('c4866e'), C('96775e'), C('342026'), C('442d2c'), C('a89079')
HEAD8 = idle.crop((24, 17, 32, 25)); HEAD6 = idle.crop((24, 18, 32, 24))
blank = lambda: Image.new('RGBA', (64, 64), (0, 0, 0, 0))


MOONC = C('c6b8ae')
_bp = body.load()
LEGS = blank(); TORSO = blank(); CAPEL = blank()
for y in range(64):
    for x in range(64):
        q = _bp[x, y]
        if not q[3]: continue
        if q in CAPE or q == MOONC: CAPEL.putpixel((x, y), q)
        elif y >= 49 and 32 <= x <= 45: LEGS.putpixel((x, y), q)
        else: TORSO.putpixel((x, y), q)


def shift_body(dy):
    """v2(11/23 사용자 '망토 늘어남 부자연'): 망토·몸통은 한 덩어리로 dy 이동(망토 길이 고정), 다리만 늘이고 줄여 발 고정"""
    lp = LEGS.load(); legs = blank(); o = legs.load()
    for y in range(49, 56):
        for x in range(64): o[x, y] = lp[x, y]
    if dy < 0:                                   # 몸이 올라감: 다리 윗줄(49)을 위로 늘림
        for y in range(49 + dy, 49):
            for x in range(64): o[x, y] = lp[x, 49]
    elif dy > 0:                                 # 몸이 내려감: 다리 위쪽 dy행을 없앰(발 고정)
        for y in range(49, 49 + dy):
            for x in range(64): o[x, y] = (0, 0, 0, 0)
    out = legs
    out.alpha_composite(move(TORSO, 0, dy)); out.alpha_composite(move(CAPEL, 0, dy))
    return out


def move(img, dx, dy):
    out = blank(); out.paste(img, (dx, dy)); return out


def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0)) or 1
    return [(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n)) for t in range(n + 1)]


def haft(p, pts, horizontal=False):
    for i, (x, y) in enumerate(pts):
        if horizontal:
            p[x, y] = E if i % 4 != 1 else WR; p[x, y + 1] = D
        else:
            p[x, y] = D; p[x + 1, y] = WR if i % 4 == 1 else E


def arm(p, a, b, side):
    """팔뚝: 망토 틈(a)에서 손(b)까지. 피부 2px, 바깥(side 쪽) 어두운 선"""
    for x, y in line(a, b):
        p[x, y] = SK; p[x + 1, y] = SH if side < 0 else SK
        p[x - 1 if side < 0 else x + 2, y] = D


def hand(p, x0, y0, w):
    for x in range(x0, x0 + w):
        p[x, y0] = SK; p[x, y0 + 1] = SK; p[x, y0 + 2] = D


def frame(dy, head, haft_pts, arms, hands, horizontal=False):
    out = shift_body(dy)
    hp = blank(); haft(hp.load(), haft_pts, horizontal); out.alpha_composite(hp)
    out.alpha_composite(head)
    ap = blank(); p = ap.load()
    for a, b, side in arms: arm(p, a, b, side)
    for h in hands: hand(p, *h)
    out.alpha_composite(ap)
    return out


# v3 팔(11/23 사용자 '팔이 끊긴 것처럼 보임'): 바깥 어두운 선·손 아래 어두운 행 없이, 팔뚝이 손까지 끊김 없이 이어짐
def arm3(p, a, b, side):
    for x, y in line(a, b):
        p[x, y] = SK; p[x - side, y] = SH          # 몸 안쪽 면만 그늘


def hand3(p, x0, y0):
    for x in range(x0, x0 + 4):
        p[x, y0] = SK; p[x, y0 + 1] = SH if x in (x0, x0 + 3) else SK


def frame3(dy, head, haft_pts, arms, hands):
    out = shift_body(dy)
    hp = blank(); haft(hp.load(), haft_pts); out.alpha_composite(hp)
    out.alpha_composite(head)
    ap = blank(); p = ap.load()
    for a, b, side in arms: arm3(p, a, b, side)
    for h in hands: hand3(p, *h)
    out.alpha_composite(ap)
    return out


V = lambda x, y0, y1: [(x, y) for y in range(y0, y1 + 1)]
F = {}
F[1] = idle.copy()
F[2] = frame(-1, move(HEAD8, 26, 9), V(30, 17, 42), [((40, 32), (33, 31), 1)], [(29, 26, 4), (29, 31, 4)])
F[3] = frame(-2, move(HEAD6, 30, 6), V(34, 12, 33), [((32, 29), (33, 21), -1), ((40, 30), (36, 24), 1)], [(33, 19, 4), (33, 24, 4)])
F[4] = frame(-3, move(HEAD6, 32, 4), V(35, 10, 25), [((33, 28), (35, 16), -1), ((40, 29), (38, 19), 1)], [(35, 14, 4), (35, 18, 4)])
# v3: 몸 -1(다리 1px만 늘어남), 망치·손 위치 그대로, 팔뚝이 손에 바로 이어짐
F[5] = frame3(-1, move(HEAD6, 32, 4), V(35, 10, 26), [((33, 29), (34, 19), -1), ((40, 29), (37, 15), 1)], [(34, 13), (34, 17)])
F[6] = F[5].copy()
F[7] = frame(1, move(L4, 0, -8), V(35, 28, 37), [((32, 34), (34, 35), -1), ((40, 34), (37, 32), 1)], [(35, 31, 3), (34, 35, 4)])
# v3: 망토 틈에서 손까지 팔뚝을 곧게, 가슴 안쪽 어두운 선 없음
F[8] = frame3(3, L4, V(35, 35, 45), [((32, 36), (34, 42), -1), ((40, 36), (37, 39), 1)], [(34, 40), (34, 43)])
F[9] = frame(4, L4, V(35, 35, 45), [((32, 38), (34, 44), -1), ((40, 37), (37, 41), 1)], [(35, 41, 3), (34, 44, 4)])
F[10] = frame(2, move(L4, -3, -5), V(33, 37, 40) + V(34, 30, 36), [((32, 36), (33, 38), -1), ((40, 35), (36, 35), 1)], [(33, 35, 4), (32, 38, 4)])
F[11] = frame(0, move(HEAD8.rotate(90), 17, 30), [(x, 35) for x in range(25, 36)], [((33, 33), (30, 35), -1), ((40, 33), (34, 36), 1)], [(29, 34, 3), (33, 35, 3)], horizontal=True)
# f12: 승인 정지의 망치·팔 층을 (+1,+2) 옮김(핵심 자세 f12 위치), 바닥(y55) 아래는 자름
ham = Image.composite(idle, blank(), rmask)
F[12] = body.copy(); h12 = move(ham, 1, 2); hp = h12.load()
for y in range(56, 64):
    for x in range(64): hp[x, y] = (0, 0, 0, 0)
F[12].alpha_composite(h12)
F[13] = idle.copy()
# f6 버티기: 망토 끝단 1px 늦게 내려옴
p5 = F[5].load(); p6 = F[6].load()
for x in range(64):
    ys = [y for y in range(44, 62) if p5[x, y] in CAPE]
    if ys and p5[x, ys[-1] + 1][3] == 0: p6[x, ys[-1] + 1] = p5[x, ys[-1]]
sheet = Image.new('RGBA', (64 * 13, 64), (0, 0, 0, 0))
for i in range(1, 14):
    F[i].save('frames/f%02d.png' % i); sheet.paste(F[i], (64 * (i - 1), 0))
sheet.save('slab_smash_s_unified_sheet.png')
print('ok', sheet.size)
