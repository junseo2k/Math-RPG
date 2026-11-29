# 타격 효과 2종 (2026-11-24 사용자: 캐릭터 모션 + 타격 효과까지만, 지형 변화는 게임 지형 시스템 몫)
# 캐릭터 접촉 f8(인덱스 7)에 같은 위치로 붙여 5장(12fps, 0.42초) 재생하는 짧은 효과. 남는 지형(물 지형·마른 땅)은 그리지 않음.
# 64x64, 피벗 (32,56) = 캐릭터와 같은 좌표 → 접촉점 (28,55). 보스 팔레트 색만, 알파 0/255.
# dry: 마른 바닥에서 찍음 → 금이 짧게 퍼지고 석판 조각이 튀어 떨어짐, 틈에서 물이 살짝 튐(물 지형으로 바뀌는 신호)
# wet: 물 위에서 찍음 → 둘레 물방울·물결이 자루 끝으로 빨려 들고, 마지막에 작은 금(마른 지형으로 바뀌는 신호)
import math, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
W1, W2, FOAM = C('3a4375'), C('2e3463'), C('c6b8ae')
ST1, ST2, ST3, CRK = C('75665b'), C('60594f'), C('504a41'), C('161218')
CX, CY, N = 28, 55, 5
ANG = [160, 200, 235, 305, 340, 20]


def pt(a, r, cy=CY):
    return round(CX + r * math.cos(math.radians(a))), round(cy + 0.35 * r * math.sin(math.radians(a)))


def put(p, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64: p[x, y] = c


def cracks(p, L, col):
    for k, a in enumerate(ANG):
        for i in range(2, max(2, L - (k % 3)) + 1):
            x, y = pt(a + (i % 3) * 6 - 6, i); put(p, x, y, col)


SHARDS = [(-1.6, -2.8), (1.8, -2.4), (-2.6, -1.3), (2.8, -1.5), (-0.7, -3.3), (1.1, -3.0)]


def dry(t):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); p = im.load()
    cracks(p, (5, 8, 9, 7, 4)[t], CRK)                      # 금: 퍼졌다가 짧아짐(지형 쪽이 이어받음)
    for i, (vx, vy) in enumerate(SHARDS):                   # 석판 조각 포물선
        x = CX + vx * (t + 1); y = CY - 2 + vy * (t + 1) + 0.9 * (t + 1) ** 2
        if y <= CY + 1:
            c = (ST1, ST2, ST3)[i % 3]
            for dx, dy in ((0, 0), (1, 0), (0, 1)) if i % 2 == 0 else ((0, 0), (1, 0)): put(p, round(x) + dx, round(y) + dy, c)
    for j in range((0, 4, 6, 3, 0)[t]):                     # 틈에서 튀는 물(가는 기둥 + 물보라)
        put(p, CX - 1, CY - 1 - j, W1); put(p, CX + 2, CY - 1 - j, W1)
    if t in (2, 3):
        for a in (150, 30): x, y = pt(a, 5 + 2 * t, CY - 4); put(p, x, y, FOAM)
    return im


def wet(t):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); p = im.load()
    r = (12, 9, 6, 3, 0)[t]
    if r:                                                    # 물결 고리가 자루 끝으로 좁혀짐
        for a in range(0, 360, 12):
            x, y = pt(a, r); put(p, x, y, W2 if a % 24 else W1)
    for a in ANG:                                            # 물방울·물줄기가 안쪽으로
        r1 = (14, 11, 8, 5, 0)[t]
        for i in range(max(2, r1 - 3), r1 + 1):
            x, y = pt(a, i); put(p, x, y, W1)
        if r1: x, y = pt(a, max(2, r1 - 3)); put(p, x, y, FOAM)
    if t >= 1: put(p, CX - 1, CY + 1, FOAM); put(p, CX + 2, CY + 1, FOAM)     # 자루 끝에 모이는 물빛
    if t >= 3: cracks(p, (0, 0, 0, 4, 6)[t], CRK)            # 마지막에 작은 금
    return im


ch = Image.open('08_final/boss_servant19_shared_butt_tap_s.png').convert('RGBA')
os.makedirs('06_impact/frames', exist_ok=True)
for name, fn in (('dry', dry), ('wet', wet)):
    frs = [fn(t) for t in range(N)]
    sh = Image.new('RGBA', (64 * N, 64), (0, 0, 0, 0))
    for i, f in enumerate(frs): sh.paste(f, (64 * i, 0)); f.save('06_impact/frames/impact_%s_%d.png' % (name, i))
    sh.save('06_impact/boss_servant19_impact_%s_s.png' % name)
    # 캐릭터 15장 + 효과(f8~f12에 얹음, 캐릭터 아래) 미리보기
    gs = []; comp = Image.new('RGBA', (64 * 15, 64), (0, 0, 0, 0))
    for k in range(15):
        c = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        if 7 <= k < 7 + N: c.alpha_composite(frs[k - 7])
        c.alpha_composite(ch.crop((64 * k, 0, 64 * k + 64, 64))); comp.paste(c, (64 * k, 0))
        bg = Image.new('RGBA', (64, 64), (96, 90, 84, 255)); bg.alpha_composite(c)
        b = bg.resize((256, 256), Image.NEAREST); ImageDraw.Draw(b).text((4, 3), 'f%d' % (k + 1) + (' IMPACT' if k == 7 else ''), fill=(255, 255, 0) if k == 7 else (230, 230, 230)); gs.append(b)
    comp.save('06_impact/preview_%s_with_char_s.png' % name)
    gs[0].save('06_impact/%s_with_char_12fps_x4.gif' % name, save_all=True, append_images=gs[1:], duration=[83] * 14 + [583], loop=0, disposal=2)
    print(name, sh.size, 'colors', len({q[:3] for q in sh.get_flattened_data() if q[3]}), 'alpha', sorted(set(sh.getchannel('A').get_flattened_data())), 'bbox', sh.getbbox())
ga = Image.open('06_impact/dry_with_char_12fps_x4.gif'); gb = Image.open('06_impact/wet_with_char_12fps_x4.gif'); both = []
for i in range(15):
    ga.seek(i); gb.seek(i); f = Image.new('RGB', (512, 256)); f.paste(ga.convert('RGB'), (0, 0)); f.paste(gb.convert('RGB'), (256, 0))
    d = ImageDraw.Draw(f); d.text((4, 244), 'dry ground -> becomes water', fill=(255, 200, 80)); d.text((260, 244), 'on water -> becomes dry', fill=(120, 200, 255)); both.append(f)
both[0].save('06_impact/dry_wet_side_by_side_12fps_x4.gif', save_all=True, append_images=both[1:], duration=[83] * 14 + [583], loop=0)
z = Image.new('RGBA', (64 * N * 2, 128), (96, 90, 84, 255))
for r, name in enumerate(('dry', 'wet')):
    for i in range(N): z.alpha_composite(Image.open('06_impact/frames/impact_%s_%d.png' % (name, i)), (64 * i * 2 // 2 + 64 * i, 64 * r))
z.crop((0, 0, 64 * N * 2, 128)).resize((64 * N * 2 * 3, 128 * 3), Image.NEAREST).save('06_impact/impact_frames_x3.png')
