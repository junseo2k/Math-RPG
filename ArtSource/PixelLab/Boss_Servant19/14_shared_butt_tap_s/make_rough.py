# 19시 시종 A·B 공용 모션 v2 — '한 손으로 망치를 들어 자루 끝으로 바닥 찍기' 남쪽 타이밍 밑그림 (2026-11-24)
# 10프레임 12fps(0.83초), 64x64, 피벗 (32,56). 망치 머리는 계속 위, 자루는 거의 수직. 공용 접촉점 = 정지 자세의 자루 끝 (28,55).
# 주손 M(주황) = 화면 왼쪽 손(자루 위쪽), 보조 손 X(하늘) = 몸을 가로질러 자루 아래를 잡던 손 → 허리 옆.
from PIL import Image, ImageDraw
import os
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('01_rough', exist_ok=True)
HOOD, BODY, LEG, CAPE = (58, 67, 117), (150, 120, 94), (90, 67, 59), (40, 46, 90)
ARM_M, ARM_X, HAFT, HEAD, BUTT = (230, 120, 90), (120, 200, 230), (110, 75, 50), (110, 110, 110), (255, 215, 0)
CONTACT = (28, 55)
# up = 망치 전체를 올린 양(px), dy = 몸 내림, sh = 어깨 추가 내림, cape = 망토 끝 지연
F = [
    dict(lab='idle',     up=0, dy=0, sh=0, X=(28, 36), cape=0),
    dict(lab='RELEASE',  up=0, dy=0, sh=0, X=(43, 41), cape=0),
    dict(lab='lift',     up=2, dy=0, sh=0, X=(43, 41), cape=0),
    dict(lab='PEAK',     up=4, dy=-1, sh=0, X=(43, 40), cape=1),
    dict(lab='CONTACT',  up=0, dy=1, sh=1, X=(43, 42), cape=-1),
    dict(lab='settle',   up=0, dy=2, sh=1, X=(43, 43), cape=-1),
    dict(lab='hold',     up=0, dy=2, sh=0, X=(43, 43), cape=1),
    dict(lab='hold',     up=0, dy=1, sh=0, X=(42, 42), cape=0),
    dict(lab='REGRIP',   up=0, dy=0, sh=0, X=(29, 37), cape=1),
    dict(lab='idle',     up=0, dy=0, sh=0, X=(28, 36), cape=0),
]
EV = {2: 'RELEASE', 4: 'PEAK = butt off ground', 5: 'CONTACT = butt hits ground', 9: 'REGRIP'}


def frame(f):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    dy, sh, up = f['dy'], f['sh'], f['up']; hem = 50 + max(dy, 0) // 2 + f['cape']
    d.polygon([(30, 27 + dy), (43, 27 + dy), (46, hem), (27, hem)], fill=CAPE + (255,))
    for hx, fx, kx in ((34, 33, 33 - max(dy, 0) // 2), (39, 40, 40 + max(dy, 0) // 2)):
        d.line([(hx, 48 + dy), (kx, 52 + dy // 2), (fx, 55)], fill=LEG + (255,), width=2)
    d.rectangle([31, 28 + dy, 42, 48 + dy], fill=BODY + (255,))
    d.ellipse([31, 17 + dy, 42, 27 + dy], fill=HOOD + (255,)); d.ellipse([34, 20 + dy, 39, 26 + dy], fill=(22, 18, 24, 255))
    # 망치: 머리(위) y17~24, 자루 x27~28 y25~55 — 전체를 up만큼 올림
    d.rectangle([24, 17 - up, 31, 24 - up], fill=HEAD)
    d.rectangle([27, 25 - up, 28, 55 - up], fill=HAFT)
    d.rectangle([27, 55 - up, 28, 55 - up], fill=BUTT)                     # 자루 끝 표시
    M = (28, 31 - up)                                                        # 주손은 자루 같은 자리를 쥔 채 망치와 함께 움직임(몸이 내려앉으면 팔이 굽음)
    d.line([(32, 29 + dy + sh), M], fill=ARM_M + (255,), width=2)
    d.line([(41, 29 + dy + sh), f['X']], fill=ARM_X + (255,), width=2)
    for c, col in ((M, ARM_M), (f['X'], ARM_X)): d.rectangle([c[0] - 1, c[1] - 1, c[0], c[1]], fill=col + (255,))
    return im


frames = [frame(f) for f in F]
sheet = Image.new('RGBA', (64 * len(F), 64), (0, 0, 0, 0))
for i, fr in enumerate(frames): sheet.paste(fr, (64 * i, 0))
sheet.save('01_rough/butt_tap_s_rough_sheet.png')
ghost = Image.open('../05_hammer_idle_4dir/02_final/boss_servant19_hammer_idle_south.png').convert('RGBA')
S = 4


def guide(i, fr):
    n = i + 1; bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255))
    if n in (1, len(F)):
        g = ghost.copy(); g.putalpha(g.getchannel('A').point(lambda a: 70 if a else 0)); bg.alpha_composite(g)
    bg.alpha_composite(fr)
    b = bg.resize((256, 256), Image.NEAREST); d = ImageDraw.Draw(b)
    d.rectangle([16, 16, 239, 239], outline=(110, 110, 110)); d.line([(0, 224), (256, 224)], fill=(60, 140, 255)); d.line([(128, 0), (128, 256)], fill=(60, 140, 255))
    cx, cy = CONTACT; d.ellipse([cx * S - 6, cy * S - 6, cx * S + 10, cy * S + 10], outline=(255, 40, 40) if n >= 5 else (120, 60, 60), width=2)
    d.text((4, 3), 'f%d %s' % (n, F[i]['lab']), fill=(255, 255, 0) if n in EV else (230, 230, 230))
    if n in (4, 5): d.text((4, 14), EV[n], fill=(255, 200, 80))
    return b


gs = [guide(i, fr) for i, fr in enumerate(frames)]
row = Image.new('RGBA', (256 * 5, 512), (30, 30, 36, 255))
for i, g in enumerate(gs): row.paste(g, ((i % 5) * 256, (i // 5) * 256))
row.save('01_rough/butt_tap_s_rough_frames_x4.png')
gs[0].save('01_rough/butt_tap_s_rough_12fps_x4.gif', save_all=True, append_images=gs[1:], duration=[83] * (len(F) - 1) + [583], loop=0, disposal=2)
bb = [fr.getbbox() for fr in frames]
print('ok', sheet.size, 'extent', min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb) - 1, max(b[3] for b in bb) - 1)
