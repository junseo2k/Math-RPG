# A·B 효과 레이어 (2026-11-24 사용자 "보스 저 패턴 완성본으로"). 캐릭터 15장(08_final)과 같은 64x64·피벗·12fps, 접촉 f8(인덱스 7)부터.
# 접촉점 = 자루 끝 (28,55). 바닥은 저시점이라 세로 0.35배로 눌린 타원. 효과는 별도 PNG(게임에서 캐릭터 아래에 그림), 캐릭터와 합친 미리보기도 만듦.
# 색은 보스 팔레트(20색) 안: 물 3a4375·2e3463·292749 + 물보라 c6b8ae, 돌·석판 60594f·504a41·3e3932·75665b, 균열 342026·161218.
# A 석판 파쇄: 자루 끝에서 금이 바깥으로 뻗고 석판 조각이 튀어 떨어짐, 그 틈에서 물이 솟아 퍼짐 → 물 지형이 남음.
# B 물 흡수: 바닥에 깔린 물줄기가 자루 끝으로 모이며 웅덩이가 줄어듦 → 마른 땅과 균열이 남음.
import math, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
W1, W2, W3, FOAM = C('3a4375'), C('2e3463'), C('292749'), C('c6b8ae')
ST1, ST2, ST3, ST4 = C('75665b'), C('60594f'), C('504a41'), C('3e3932')
CRK, CRK2 = C('342026'), C('161218')
CX, CY = 28, 55
N, HIT = 15, 8
ANG = [160, 200, 235, 305, 340, 20, 120]


def pt(a, r, cy=CY):
    return round(CX + r * math.cos(math.radians(a))), round(cy + 0.35 * r * math.sin(math.radians(a)))


def put(p, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64: p[x, y] = c


def ellipse(p, rx, ry, inner, outer, cy=CY):
    if rx <= 0: return
    for y in range(64):
        for x in range(64):
            v = ((x - CX) / rx) ** 2 + ((y - cy) / max(ry, 0.6)) ** 2
            if v <= 1: put(p, x, y, outer if v > 0.55 else inner)


def cracks(p, length, col=CRK):
    for k, a in enumerate(ANG):
        L = max(0, length - (k % 3) * 2)
        for i in range(2, L + 1):
            x, y = pt(a + (i % 4) * 5 - 7, i); put(p, x, y, col)


# ---------- A 석판 파쇄 ----------
SHARDS = [(-1.4, -2.6), (1.6, -2.2), (-2.4, -1.2), (2.6, -1.4), (-0.6, -3.2), (1.0, -2.9)]   # 화면 기준 초속(px/장)


def fx_A(k):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); p = im.load(); t = k - HIT
    if t < 0: return im
    # 바닥: 금 간 석판(갈라진 판) → f10부터 물이 틈에서 차오름
    ellipse(p, min(9, 4 + 2 * t), min(3.2, 1.4 + 0.6 * t), ST3, ST4)
    cracks(p, min(11, 4 + 3 * t), CRK2)
    if t >= 2:
        ellipse(p, min(10, 2 + 2 * (t - 2)), min(3.4, 0.8 + 0.7 * (t - 2)), W2, W3)        # 물 지형이 넓어짐
        cracks(p, min(11, 4 + 3 * t), W1)                                                   # 틈을 따라 물빛
    # 석판 조각: 접촉 순간 튀어 올라 포물선으로 떨어짐(4장)
    if t <= 4:
        for i, (vx, vy) in enumerate(SHARDS):
            x = CX + vx * (t + 1); y = CY - 2 + vy * (t + 1) + 0.9 * (t + 1) ** 2
            if y > CY + 1: continue
            c = (ST1, ST2, ST3)[i % 3]
            for dx, dy in ((0, 0), (1, 0), (0, 1)) if i % 2 == 0 else ((0, 0), (1, 0)): put(p, round(x) + dx, round(y) + dy, c)
    # 물기둥: f9~f11 틈에서 솟았다 내려앉음
    H = {1: 6, 2: 9, 3: 5, 4: 2}.get(t, 0)
    for j in range(H):
        y = CY - 1 - j
        for dx in (-1, 0, 1, 2):
            if abs(dx - 0.5) < 2 - j / max(H, 1): put(p, CX + dx - 3 if dx < 0 else CX + dx + 1, y, W1 if j < H - 1 else FOAM)
    if t in (2, 3):
        for a in (150, 30, 200, 340):                                                        # 물보라 방울
            x, y = pt(a, 6 + 2 * t, CY - 3); put(p, x, y, FOAM)
    return im


# ---------- B 물 흡수 ----------
def fx_B(k):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); p = im.load(); t = k - HIT
    if t < -3: return im
    if t < 0:                                                                                # 전조(f5~f7): 이미 깔린 물웅덩이
        ellipse(p, 11, 3.6, W2, W3); return im
    rx = max(0, 11 - 3 * t); ry = max(0, 3.6 - 1.0 * t)
    if t >= 1: ellipse(p, min(11, 5 + 2 * t), min(3.6, 1.8 + 0.6 * t), ST2, ST3)          # 물 빠진 자리 = 마른 땅
    ellipse(p, rx, ry, W2, W3)
    for a in ANG:                                                                            # 물줄기가 바깥에서 자루 끝으로
        r1 = max(1, 14 - 4 * t); r0 = max(1, r1 - 4)
        if t <= 3:
            for i in range(r0, r1 + 1):
                x, y = pt(a, i); put(p, x, y, W1)
            x, y = pt(a, r0); put(p, x, y, FOAM)
    if t >= 2: cracks(p, min(11, 3 + 3 * (t - 1)), CRK)                                      # 판정 f10부터 균열
    if t in (0, 1, 2):                                                                       # 자루 끝에 모이는 물빛
        put(p, CX - 1, CY + 1, FOAM); put(p, CX + 2, CY + 1, FOAM)
    return im


ch = Image.open('08_final/boss_servant19_shared_butt_tap_s.png').convert('RGBA')
os.makedirs('05_fx', exist_ok=True)
for name, fn in (('A_slab', fx_A), ('B_absorb', fx_B)):
    frs = [fn(k) for k in range(1, N + 1)]
    sh = Image.new('RGBA', (64 * N, 64), (0, 0, 0, 0)); comp = Image.new('RGBA', (64 * N, 64), (0, 0, 0, 0))
    for i, f in enumerate(frs):
        sh.paste(f, (64 * i, 0)); c = f.copy(); c.alpha_composite(ch.crop((64 * i, 0, 64 * i + 64, 64))); comp.paste(c, (64 * i, 0))
    sh.save('05_fx/fx_%s_s.png' % name); comp.save('05_fx/preview_%s_with_char_s.png' % name)
    gs = []
    for i in range(N):
        bg = Image.new('RGBA', (64, 64), (96, 90, 84, 255)); bg.alpha_composite(comp.crop((64 * i, 0, 64 * i + 64, 64)))
        b = bg.resize((256, 256), Image.NEAREST); ImageDraw.Draw(b).text((4, 3), 'f%d' % (i + 1), fill=(255, 255, 0) if i + 1 == HIT else (230, 230, 230)); gs.append(b)
    gs[0].save('05_fx/%s_complete_12fps_x4.gif' % name, save_all=True, append_images=gs[1:], duration=[83] * (N - 1) + [583], loop=0, disposal=2)
    cols = {q[:3] for q in sh.get_flattened_data() if q[3]}
    print(name, 'colors', len(cols), 'alpha', sorted(set(sh.getchannel('A').get_flattened_data())))
# A·B 나란히 GIF
ga = Image.open('05_fx/A_slab_complete_12fps_x4.gif'); gb = Image.open('05_fx/B_absorb_complete_12fps_x4.gif'); both = []
for i in range(N):
    ga.seek(i); gb.seek(i); f = Image.new('RGB', (512, 256)); f.paste(ga.convert('RGB'), (0, 0)); f.paste(gb.convert('RGB'), (256, 0))
    ImageDraw.Draw(f).text((4, 244), 'A slab smash', fill=(255, 200, 80)); ImageDraw.Draw(f).text((260, 244), 'B water absorb', fill=(120, 200, 255)); both.append(f)
both[0].save('05_fx/AB_side_by_side_12fps_x4.gif', save_all=True, append_images=both[1:], duration=[83] * (N - 1) + [583], loop=0)
