# A·B 공용 모션 남쪽 도트 키 포즈 (2026-11-24 밑그림 승인 후). f2 보조 손 뗌, f4 한 손 최고점, f7 바닥 접촉.
# 몸·망토 = 석판 파쇄 v2와 같음(06_unified 몸 + 10_cape_curve 망토: 왼쪽 좁게·초승달 없음). 망치 = 승인 정지의 머리·자루 픽셀.
# 주손 = 화면 왼쪽 손(정지에서 자루 위를 잡은 손), 보조 손 = 몸을 가로질러 자루 아래를 잡던 손 → 오른쪽 허리 옆.
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '07_slab_smash_s')


def load_defs(path, stop):
    src = open(path, encoding='utf-8').read(); src = src[:src.index(stop)]
    cwd = os.getcwd(); os.chdir(os.path.dirname(path)); ns = {'__file__': path}; exec(compile(src, path, 'exec'), ns); os.chdir(cwd); return ns


R = load_defs(os.path.join(A, '06_unified', 'rebuild.py'), 'V = lambda')
K = load_defs(os.path.join(A, '10_cape_curve', 'cape_curve.py'), 'PLAN =')
os.chdir(HERE); os.makedirs('02_keypose', exist_ok=True)
IDLE_P = os.path.join(HERE, '..', '05_hammer_idle_4dir', '02_final', 'boss_servant19_hammer_idle_south.png')
idle = Image.open(IDLE_P).convert('RGBA'); ip = idle.load()
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
D, E, LT, MID = C('342026'), C('442d2c'), C('a89079'), C('8e8179')
SKIN = {C(h)[:3] for h in ('c4866e', '96775e')}
import sys; sys.path.insert(0, HERE); import blue_head as BH
HEAD = BH.blue_head8(idle.crop((24, 17, 32, 25)))   # 11/24 파란 머리 + 초승달 (갈색 이전 키는 02_keypose_brown/)                          # 승인 머리 8×8 (넓은 면 정면, 쐐기 위)
# 승인 자루 오른쪽 줄 색(손 자리는 위아래 자루색으로 메움) — 감김 띠 무늬 유지
RIGHT = []
for y in range(25, 56):
    q = ip[28, y]
    RIGHT.append(q if q[3] and q[:3] not in SKIN else None)
for i in range(len(RIGHT)):
    if RIGHT[i] is None: RIGHT[i] = next((RIGHT[j] for j in range(i, -1, -1) if RIGHT[j]), E)


def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0)) or 1
    return [(round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n)) for t in range(n + 1)]


def hammer(head_xy, top, bottom, body, adapt=False, head=None):
    """머리 왼쪽 위 = head_xy, 자루는 top(머리 밑)→bottom(자루 끝) 2px. 밑 몸색이 밝으면 그대로, 어두우면 밝은 줄을 왼쪽에도 써서 보이게"""
    im = R['blank'](); p = im.load(); bp = body.load()
    pts = line(top, bottom)
    for i, (x, y) in enumerate(pts):
        r = RIGHT[min(len(RIGHT) - 1, round(i * (len(RIGHT) - 1) / max(1, len(pts) - 1)))]
        # 세운 망치(f2·f4)는 승인 자루 색 그대로. 몸 앞을 지나는 f7만 밑이 어두우면(바지) 밝은 두 줄로 바꿔 보이게
        dark_under = adapt and any(bp[xx, y][3] and sum(bp[xx, y][:3]) / 3 < 110 for xx in (x, x + 1))
        p[x, y], p[x + 1, y] = (MID, LT) if dark_under else (D, r)
    im.alpha_composite(head or HEAD, head_xy)
    return im


def hand2(p, x, y):                                          # 주먹 2×3 (자루를 감쌈)
    for dx in (0, 1):
        for dy in (0, 1, 2): p[x + dx, y + dy] = C('c4866e') if dy < 2 else C('96775e')


def pose(dy, ham, main_arm, main_hand, aux_arm, aux_hand, lift, head=None):
    # 11/24: 파란 머리가 망토색과 같아 recape(망토색 픽셀 교체)에 지워짐 → 몸에 먼저 망토를 입힌 뒤 망치·팔을 얹음
    body = R['shift_body'](dy)
    body, _ = K['recape'](body, lift, 0); K['hide_moon'](body)
    out = body.copy(); out.alpha_composite(hammer(*ham, body, adapt=dy > 0, head=head))
    ap = R['blank'](); q = ap.load()
    R['arm3'](q, *main_arm, -1); hand2(q, *main_hand)
    R['arm3'](q, *aux_arm, 1); hand2(q, *aux_hand)
    out.alpha_composite(ap)
    return out


KEYS = {
    # f2 보조 손 뗌: 망치·주손은 정지 그대로, 보조 손은 오른쪽 허리 옆(x42~43, y40~42)
    2: dict(dy=0, ham=((24, 17), (27, 25), (27, 55)), main_arm=((31, 31), (29, 31)), main_hand=(27, 30), aux_arm=((41, 31), (42, 39)), aux_hand=(42, 40), lift=0),
    # f4 한 손 최고점: 망치 4px 위·1px 왼쪽(머리 위끝 y13, 정지 후드 위끝 y18보다 5px 위), 주손 y26, 팔이 위로 굽음
    4: dict(dy=-1, ham=((23, 13), (26, 21), (26, 50)), main_arm=((31, 30), (28, 27)), main_hand=(26, 26), aux_arm=((41, 30), (42, 38)), aux_hand=(42, 39), lift=1),
    # f7 접촉: 머리(넓은 면 아래)가 공용 접촉점 (34,57)에 — 머리 x30~37·y50~57, 자루는 머리 위에서 손(32,42)을 지나 자루 끝(31,34)까지(앞으로 기울어 짧게 보임)
    # 11/24 접촉 자루가 몸 위에 묻혀 머리만 떨어져 보였음 → 자루를 망토 왼쪽 위로 비스듬히 지나게 함
    7: dict(dy=2, ham=((30, 50), (33, 49), (25, 33)), main_arm=((31, 33), (29, 39)), main_hand=(28, 40), aux_arm=((41, 33), (43, 41)), aux_hand=(42, 42), lift=-1),
    # 유지(로컬): f8 = 망토 끝이 늦게 내려와 1px 처짐→제자리, f9 = 같은 자세에서 망토 원래대로(밑그림 hold 2장)
    8: dict(dy=2, ham=((30, 50), (33, 49), (25, 33)), main_arm=((31, 33), (29, 39)), main_hand=(28, 40), aux_arm=((41, 33), (43, 41)), aux_hand=(42, 42), lift=-2),
    9: dict(dy=2, ham=((30, 50), (33, 49), (25, 33)), main_arm=((31, 33), (29, 39)), main_hand=(28, 40), aux_arm=((41, 33), (43, 41)), aux_hand=(42, 42), lift=0),
    # f10 복귀: 생성본(머리가 위, 자루 끝이 바닥 쪽)은 손잡이로 찍는 것처럼 보여 빼고, 내려온 호를 되짚어 머리가 왼쪽 아래 앞으로 들림(f6과 같은 자세)
    10: dict(dy=1, ham=((21, 42), (27, 42), (34, 31)), main_arm=((31, 32), (30, 35)), main_hand=(29, 35), aux_arm=((41, 32), (42, 40)), aux_hand=(42, 41), lift=1),
    # 11/24 사용자 '망치 모양 그대로 내려와 손잡이로 땅을 찍는 느낌' → 머리가 앞장서 도는 호로 바꿈(f5·f6 로컬, 생성본 대신)
    # f5: 망치가 화면 왼쪽으로 눕혀짐(머리 x16~23·y26~33, 90° 돌린 머리, 자루는 손을 지나 가슴 앞까지 가로)
    5: dict(dy=0, ham=((16, 26), (24, 30), (34, 30)), main_arm=((31, 31), (28, 30)), main_hand=(26, 29), aux_arm=((41, 31), (42, 39)), aux_hand=(42, 40), lift=0, head='rot90'),
    # f6: 머리가 왼쪽 아래 앞으로 내려옴(머리 x21~28·y42~49, 넓은 면 정면), 자루는 머리에서 손을 지나 오른쪽 위로 비스듬히
    6: dict(dy=1, ham=((21, 42), (27, 42), (34, 31)), main_arm=((31, 32), (30, 35)), main_hand=(29, 35), aux_arm=((41, 32), (42, 40)), aux_hand=(42, 41), lift=-1),
}
out = {}
for k, s in KEYS.items():
    hd = HEAD.rotate(90) if s.get('head') == 'rot90' else None
    im = pose(s['dy'], s['ham'], s['main_arm'], s['main_hand'], s['aux_arm'], s['aux_hand'], s['lift'], head=hd)
    im.save('02_keypose/key_f%02d.png' % k); out[k] = im
items = [('f1 idle', idle), ('f2 RELEASE', out[2]), ('f4 PEAK', out[4]), ('f7 CONTACT', out[7])]
S = 6; W = 64 * S
sheet = Image.new('RGBA', (W * 4, W + 20), (46, 48, 58, 255)); d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(items):
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(im)
    b = bg.resize((W, W), Image.NEAREST); dd = ImageDraw.Draw(b)
    dd.line([(0, 56 * S), (W, 56 * S)], fill=(60, 140, 255)); dd.line([(32 * S, 0), (32 * S, W)], fill=(60, 140, 255)); dd.line([(0, 18 * S), (W, 18 * S)], fill=(90, 90, 140))
    dd.ellipse([34 * S - 5, 57 * S - 5, 34 * S + 5, 57 * S + 5], outline=(255, 40, 40), width=2)
    sheet.paste(b, (i * W, 20)); d.text((i * W + 4, 4), n, fill='yellow')
sheet.save('02_keypose/keyposes_compare_x6.png')
ref = {q[:3] for q in idle.get_flattened_data() if q[3]}
for k, im in out.items():
    c = {q[:3] for q in im.get_flattened_data() if q[3]}; x0, y0, x1, y1 = im.getbbox()
    print('f%d colors %d outside %d alpha %s margin L%d R%d T%d B%d' % (k, len(c), len(c - ref), sorted(set(im.getchannel('A').get_flattened_data())), x0, 64 - x1, y0, 64 - y1))
