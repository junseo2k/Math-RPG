# 19시 시종 B 모션 '물 흡수'(물길 막기) 남쪽 타이밍 밑그림 (2026-11-24). 13프레임 12fps, 64x64, 피벗 (32,56).
# 도형: 몸 사각형, 후드 원, 망토 사다리꼴(끝단 지연 표시), 팔 선(A 주황 = 위 손, B 하늘 = 아래 손),
# 망치: 자루 선 + 머리 사각형. 노랑 삼각 = 쐐기 쪽, 하늘색 선 = 넓고 평평한 다공질 면.
from PIL import Image, ImageDraw
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('01_rough', exist_ok=True)
HOOD, BODY, LEG, CAPE = (58, 67, 117), (150, 120, 94), (90, 67, 59), (40, 46, 90)
ARM_A, ARM_B = (230, 120, 90), (120, 200, 230)
HAFT, HEAD, WEDGE, FACE = (110, 75, 50), (150, 150, 150), (255, 215, 0), (80, 220, 255)
CONTACT = (35, 58)

# head: (중심x, 중심y, 모양) 모양 up=정지처럼 머리가 위·쐐기 위, tilt=돌리는 중(쐐기 왼쪽 위), down=넓은 면이 아래·쐐기 왼쪽
# grip: 자루에서 손이 잡는 쪽 끝(머리 반대쪽) / cape: 망토 끝단 y 오프셋(+ 처짐, - 들림) / sh: 어깨 추가 낮춤
F = [
    dict(lab='idle',      dy=0, A=(27, 30), B=(28, 37), head=(27.5, 20.5, 'up'),   butt=(27.5, 55), cape=0, sh=0),
    dict(lab='turn',      dy=0, A=(29, 30), B=(31, 35), head=(28, 24, 'tilt'),     butt=(32, 47), cape=0, sh=0),
    dict(lab='turn',      dy=1, A=(34, 31), B=(35, 35), head=(35, 45, 'down'),     butt=(35, 29), cape=-1, sh=0),
    dict(lab='lower',     dy=1, A=(35, 34), B=(35, 38), head=(35, 51, 'down'),     butt=(35, 32), cape=-1, sh=0),
    dict(lab='CONTACT',   dy=2, A=(35, 37), B=(35, 41), head=(35, 55, 'down'),     butt=(35, 35), cape=0, sh=0),
    dict(lab='press',     dy=3, A=(35, 38), B=(35, 42), head=(35, 55, 'down'),     butt=(35, 36), cape=1, sh=1),
    dict(lab='press',     dy=3, A=(35, 38), B=(35, 42), head=(35, 55, 'down'),     butt=(35, 36), cape=2, sh=1),
    dict(lab='hold JUDGE', dy=3, A=(35, 38), B=(35, 42), head=(35, 55, 'down'),    butt=(35, 36), cape=1, sh=0),
    dict(lab='hold',      dy=2, A=(35, 37), B=(35, 41), head=(35, 55, 'down'),     butt=(35, 35), cape=0, sh=0),
    dict(lab='release',   dy=1, A=(35, 34), B=(35, 38), head=(34, 50, 'down'),     butt=(35, 31), cape=-1, sh=0),
    dict(lab='turn back', dy=1, A=(31, 32), B=(33, 36), head=(29, 35, 'tilt'),     butt=(35, 46), cape=0, sh=0),
    dict(lab='recover',   dy=0, A=(28, 31), B=(29, 38), head=(28, 23, 'up'),       butt=(28, 54), cape=1, sh=0),
    dict(lab='idle',      dy=0, A=(27, 30), B=(28, 37), head=(27.5, 20.5, 'up'),   butt=(27.5, 55), cape=0, sh=0),
]
CONTACT_F, JUDGE_F, FX_START, RECOVER_F = 5, 8, 5, 10


def draw_head(d, cx, cy, kind):
    if kind == 'up':          # 승인 정지: 넓은 석재 면이 정면, 쐐기는 위
        d.rectangle([cx - 4, cy - 3.5, cx + 3, cy + 2.5], fill=HEAD)
        d.polygon([(cx - 2, cy - 3.5), (cx + 1, cy - 3.5), (cx - 0.5, cy - 5.5)], fill=WEDGE)
    elif kind == 'tilt':      # 돌리는 중: 쐐기가 왼쪽 위
        d.polygon([(cx - 3, cy - 4), (cx + 3, cy - 1), (cx + 1, cy + 4), (cx - 5, cy + 1)], fill=HEAD)
        d.polygon([(cx - 5, cy + 1), (cx - 3, cy - 4), (cx - 7, cy - 3)], fill=WEDGE)
        d.line([(cx - 5, cy + 1), (cx + 1, cy + 4)], fill=FACE)
    else:                     # down: 넓은 면이 바닥, 쐐기는 왼쪽(원화 오른쪽 패널)
        d.rectangle([cx - 4, cy - 3, cx + 4, cy + 2], fill=HEAD)
        d.polygon([(cx - 4, cy - 2), (cx - 4, cy + 1), (cx - 7, cy - 0.5)], fill=WEDGE)
        d.line([(cx - 4, cy + 3), (cx + 4, cy + 3)], fill=FACE)


def frame(f):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    dy, sh = f['dy'], f['sh']
    hem = 50 + max(dy, 0) // 2 + f['cape']          # 망토는 어깨에 붙고 끝단만 늦게 따라옴
    d.polygon([(30, 27 + dy), (43, 27 + dy), (46, hem), (27, hem)], fill=CAPE + (255,))
    for hx, fx, kx in ((34, 33, 33 - max(dy, 0) // 2), (39, 40, 40 + max(dy, 0) // 2)):
        d.line([(hx, 48 + dy), (kx, 52 + dy // 2), (fx, 55)], fill=LEG + (255,), width=2)
    d.rectangle([31, 28 + dy, 42, 48 + dy], fill=BODY + (255,))
    d.ellipse([31, 17 + dy, 42, 27 + dy], fill=HOOD + (255,))
    d.ellipse([34, 20 + dy, 39, 26 + dy], fill=(22, 18, 24, 255))
    hx, hy, kind = f['head']
    top = (hx, hy - 3) if kind != 'up' else (hx, hy + 2.5)
    d.line([top if kind != 'up' else (hx, hy), f['butt']], fill=HAFT + (255,), width=2)
    hd = ImageDraw.Draw(im); draw_head(hd, hx, hy, kind)
    d.line([(32, 29 + dy + sh), f['A']], fill=ARM_A + (255,), width=2)
    d.line([(41, 29 + dy + sh), f['B']], fill=ARM_B + (255,), width=2)
    for c, col in ((f['A'], ARM_A), (f['B'], ARM_B)):
        d.rectangle([c[0] - 1, c[1] - 1, c[0], c[1]], fill=col + (255,))
    return im


frames = [frame(f) for f in F]
sheet = Image.new('RGBA', (64 * len(F), 64), (0, 0, 0, 0))
for i, fr in enumerate(frames): sheet.paste(fr, (64 * i, 0))
sheet.save('01_rough/water_absorb_s_rough_sheet.png')

S = 4
ghost = Image.open('../05_hammer_idle_4dir/02_final/boss_servant19_hammer_idle_south.png').convert('RGBA')


def guide(i, fr):
    n = i + 1
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255))
    if n in (1, len(F)):
        g = ghost.copy(); g.putalpha(g.getchannel('A').point(lambda a: 70 if a else 0)); bg.alpha_composite(g)
    bg.alpha_composite(fr)
    big = bg.resize((64 * S, 64 * S), Image.NEAREST); d = ImageDraw.Draw(big)
    d.rectangle([4 * S, 4 * S, 60 * S - 1, 60 * S - 1], outline=(110, 110, 110))
    d.line([(0, 56 * S), (64 * S, 56 * S)], fill=(60, 140, 255)); d.line([(32 * S, 0), (32 * S, 64 * S)], fill=(60, 140, 255))
    cx, cy = CONTACT                                   # 물웅덩이 자리(효과 레이어 예정, 시트에는 없음)
    wet = n < CONTACT_F + 4
    d.ellipse([(cx - 7) * S, (cy - 1) * S, (cx + 7) * S, (cy + 2) * S], outline=(70, 160, 255) if wet else (150, 120, 90), width=2)
    col = (255, 255, 0) if n == CONTACT_F else (255, 120, 60) if n == JUDGE_F else (230, 230, 230)
    d.text((4, 3), 'f%d %s' % (n, F[i]['lab']), fill=col)
    if n >= FX_START and n < RECOVER_F: d.text((4, 14), 'FX water->hammer', fill=(120, 200, 255))
    return big


gs = [guide(i, fr) for i, fr in enumerate(frames)]
row = Image.new('RGBA', (64 * S * 7, 64 * S * 2), (30, 30, 36, 255))
for i, g in enumerate(gs): row.paste(g, ((i % 7) * 64 * S, (i // 7) * 64 * S))
row.save('01_rough/water_absorb_s_rough_frames_x4.png')
keys = [0, 2, 4, 7, 9, 12]                             # 키 포즈: 정지·뒤집기·접촉·유지(판정)·떼기·복귀
ks = Image.new('RGBA', (64 * S * len(keys), 64 * S), (30, 30, 36, 255))
for j, i in enumerate(keys): ks.paste(gs[i], (j * 64 * S, 0))
ks.save('01_rough/water_absorb_s_rough_keyposes_x4.png')
gs[0].save('01_rough/water_absorb_s_rough_12fps_x4.gif', save_all=True, append_images=gs[1:],
           duration=[83] * (len(F) - 1) + [583], loop=0, disposal=2)
x = [fr.getbbox() for fr in frames]
print('ok', sheet.size, 'bbox min/max', min(b[0] for b in x), min(b[1] for b in x), max(b[2] for b in x), max(b[3] for b in x))
