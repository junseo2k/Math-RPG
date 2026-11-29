# 물 흡수 별도 효과 레이어 (2026-11-24 사용자: f5 흡수 시작, f8 균열 노출). 캐릭터와 같은 64x64·피벗(32,56), 13장, 12fps.
# 게임에서는 캐릭터 아래(뒤)에 그린다. 색은 보스 팔레트 안에서만: 물 = 망토 청색 3a4375·2e3463·292749, 마른 땅·균열 = 75665b·5a433b·342026.
# f5: 웅덩이 위로 가는 물줄기가 망치 쪽으로 모이기 시작 / f6·f7: 물줄기가 가까워지고 웅덩이가 줄어듦 / f8: 물이 빠지고 회갈색 균열 노출 / f9~f13: 균열 유지
import math, os
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('05_fx/frames', exist_ok=True)
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
W1, W2, W3 = C('3a4375'), C('2e3463'), C('292749')
DRY, DRY2, CRACK = C('75665b'), C('5a433b'), C('342026')
CX, CY = 35, 58                     # 망치 넓은 면 접촉 중심(바닥 접촉면 x30~39, y58)
ANG = [200, 160, 235, 305, 20, 340, 120]                     # 물줄기·균열 방향(도, 0 = 오른쪽, 화면 아래 +)


def pt(a, r):                                                 # 저시점: 세로 0.35배로 눌린 바닥 타원
    return round(CX + r * math.cos(math.radians(a))), round(CY + 0.35 * r * math.sin(math.radians(a)))


def puddle(p, rx, ry):
    for y in range(64):
        for x in range(64):
            v = ((x - CX) / rx) ** 2 + ((y - CY) / ry) ** 2 if rx and ry else 9
            if v <= 1: p[x, y] = W3 if v > 0.6 else W2


def streams(p, r0, r1):
    for a in ANG:
        for i in range(r0, r1 + 1):
            x, y = pt(a, i)
            if 0 <= x < 64 and 0 <= y < 64: p[x, y] = W1


def cracks(p, length):
    for k, a in enumerate(ANG):
        L = length - (k % 3) * 2
        for i in range(3, L + 1):
            x, y = pt(a + (i % 4) * 4 - 6, i)                 # 살짝 꺾이는 금
            if 0 <= x < 64 and 0 <= y < 64: p[x, y] = CRACK
            if i == L and 0 <= x + 1 < 64: p[x + 1, y] = DRY2


def dry_patch(p, rx, ry):
    for y in range(64):
        for x in range(64):
            v = ((x - CX) / rx) ** 2 + ((y - CY) / ry) ** 2
            if v <= 1: p[x, y] = DRY2 if v > 0.7 else DRY        # 디더링 없이 단색 회갈색 + 가장자리 한 단계 어둡게


# 장별 계획: (웅덩이 rx, ry, 물줄기 반지름 범위, 마른 땅 반지름, 균열 길이)
PLAN = {5: (11, 3.5, (12, 14), 0, 0), 6: (9, 3, (9, 11), 0, 0), 7: (6, 2.2, (6, 8), 6, 0),
        8: (3, 1.2, (3, 4), 11, 9), 9: (0, 0, None, 11, 10)}
for k in range(10, 14): PLAN[k] = (0, 0, None, 11, 10)
fr = []
for k in range(1, 14):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); p = im.load()
    if k in PLAN:
        rx, ry, st, dr, cl = PLAN[k]
        if dr: dry_patch(p, dr, dr * 0.35)
        if rx: puddle(p, rx, ry)
        if st: streams(p, *st)
        if cl: cracks(p, cl)
    im.save('05_fx/frames/fx_f%02d.png' % k); fr.append(im)
sheet = Image.new('RGBA', (64 * 13, 64), (0, 0, 0, 0))
for i, f in enumerate(fr): sheet.paste(f, (64 * i, 0))
sheet.save('05_fx/boss_servant19_water_absorb_s_fx.png')

# 미리보기: 효과(아래) + 캐릭터(위), 12fps 4배 GIF와 f5·f8 강조 시트
ch = Image.open('04_final/boss_servant19_water_absorb_s.png').convert('RGBA')
gs = []
for i, f in enumerate(fr):
    n = i + 1; bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(f); bg.alpha_composite(ch.crop((64 * i, 0, 64 * i + 64, 64)))
    b = bg.resize((256, 256), Image.NEAREST); d = ImageDraw.Draw(b)
    d.text((4, 3), 'f%d' % n + (' FX start' if n == 5 else ' CRACK' if n == 8 else ''), fill=(255, 255, 0) if n in (5, 8) else (230, 230, 230)); gs.append(b)
gs[0].save('05_fx/water_absorb_s_with_fx_12fps_x4.gif', save_all=True, append_images=gs[1:], duration=[83] * 12 + [583], loop=0, disposal=2)
row = Image.new('RGBA', (256 * 7, 512), (30, 30, 36, 255))
for i, g in enumerate(gs): row.paste(g, ((i % 7) * 256, (i // 7) * 256))
row.save('05_fx/with_fx_frames_x4.png')
cols = set(); al = set()
for f in fr: cols |= {q[:3] for q in f.get_flattened_data() if q[3]}; al |= set(f.getchannel('A').get_flattened_data())
bb = [f.getbbox() for f in fr if f.getbbox()]
print('fx sheet', sheet.size, 'colors', len(cols), 'alpha', sorted(al), 'extent x%d-%d y%d-%d' % (min(b[0] for b in bb), max(b[2] for b in bb) - 1, min(b[1] for b in bb), max(b[3] for b in bb) - 1))
