# 19시 시종 A(석판 파쇄)·B(물 흡수) 공용 모션 — 남쪽 타이밍 밑그림 (2026-11-24). 12프레임, 12fps(1.0초), 64x64, 피벗 (32,56).
# 한 손 들기 → 짧은 호로 몸 앞 바닥에 내리기 → 짧게 멈춤 → 세우고 보조 손이 자루로 돌아와 정지.
# 주손 M(주황) = 화면 왼쪽 손(정지에서 자루 위쪽을 잡은 손), 보조 손 X(하늘) = 몸을 가로질러 자루 아래를 잡던 손.
# 망치: 자루 선 + 머리 사각형, 노랑 = 쐐기(정지처럼 머리 뒤쪽 위로 작게), 하늘색 선 = 바닥에 닿는 넓은 면.
from PIL import Image, ImageDraw
import os
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('01_rough', exist_ok=True)
HOOD, BODY, LEG, CAPE = (58, 67, 117), (150, 120, 94), (90, 67, 59), (40, 46, 90)
ARM_M, ARM_X = (230, 120, 90), (120, 200, 230)
HAFT, HEAD, WEDGE, FACE = (110, 75, 50), (150, 150, 150), (255, 215, 0), (80, 220, 255)
CONTACT = (34, 57)                  # 공용 접촉점: 망치 넓은 면 아래 중심

# head=(cx, cy): 머리 중심, butt: 자루 끝(머리 반대쪽), M·X: 손, dy: 몸 내림, sh: 어깨 추가 내림, cape: 망토 끝 지연
F = [
    dict(lab='idle',        dy=0, sh=0, M=(28, 31), X=(28, 36), head=(27.5, 20.5), butt=(27.5, 55), cape=0),
    dict(lab='RELEASE',     dy=0, sh=0, M=(28, 31), X=(43, 41), head=(27.5, 20.5), butt=(27.5, 55), cape=0),
    dict(lab='lift',        dy=0, sh=0, M=(27, 28), X=(43, 41), head=(26.5, 18.5), butt=(28, 52), cape=0),
    dict(lab='PEAK',        dy=-1, sh=0, M=(26, 27), X=(43, 40), head=(25, 16.5), butt=(29, 50), cape=1),
    dict(lab='arc',         dy=0, sh=0, M=(29, 31), X=(43, 41), head=(31, 35), butt=(24, 24), cape=0),
    dict(lab='arc',         dy=1, sh=0, M=(31, 37), X=(43, 42), head=(33, 46), butt=(29, 30), cape=-1),
    dict(lab='CONTACT',     dy=2, sh=1, M=(32, 42), X=(43, 43), head=(34, 54.5), butt=(31, 34), cape=-1),
    dict(lab='hold',        dy=2, sh=1, M=(32, 42), X=(43, 43), head=(34, 54.5), butt=(31, 34), cape=1),
    dict(lab='hold',        dy=2, sh=0, M=(32, 42), X=(43, 43), head=(34, 54.5), butt=(31, 34), cape=0),
    dict(lab='raise',       dy=1, sh=0, M=(30, 34), X=(42, 41), head=(30, 32), butt=(27, 48), cape=-1),
    dict(lab='REGRIP',      dy=0, sh=0, M=(28, 31), X=(29, 37), head=(27.5, 20.5), butt=(27.5, 55), cape=1),
    dict(lab='idle',        dy=0, sh=0, M=(28, 31), X=(28, 36), head=(27.5, 20.5), butt=(27.5, 55), cape=0),
]
EV = {2: 'RELEASE', 4: 'PEAK', 7: 'CONTACT', 11: 'REGRIP'}


def frame(f):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    dy, sh = f['dy'], f['sh']; hem = 50 + max(dy, 0) // 2 + f['cape']
    d.polygon([(30, 27 + dy), (43, 27 + dy), (46, hem), (27, hem)], fill=CAPE + (255,))
    for hx, fx, kx in ((34, 33, 33 - max(dy, 0) // 2), (39, 40, 40 + max(dy, 0) // 2)):
        d.line([(hx, 48 + dy), (kx, 52 + dy // 2), (fx, 55)], fill=LEG + (255,), width=2)
    d.rectangle([31, 28 + dy, 42, 48 + dy], fill=BODY + (255,))
    d.ellipse([31, 17 + dy, 42, 27 + dy], fill=HOOD + (255,)); d.ellipse([34, 20 + dy, 39, 26 + dy], fill=(22, 18, 24, 255))
    hx, hy = f['head']
    d.line([(hx, hy), f['butt']], fill=HAFT + (255,), width=2)
    d.rectangle([hx - 4, hy - 3.5, hx + 3, hy + 2.5], fill=HEAD)
    d.polygon([(hx - 2, hy - 3.5), (hx + 1, hy - 3.5), (hx - 0.5, hy - 5.5)], fill=WEDGE)
    d.line([(hx - 4, hy + 3), (hx + 3, hy + 3)], fill=FACE)
    d.line([(32, 29 + dy + sh), f['M']], fill=ARM_M + (255,), width=2)
    d.line([(41, 29 + dy + sh), f['X']], fill=ARM_X + (255,), width=2)
    for c, col in ((f['M'], ARM_M), (f['X'], ARM_X)): d.rectangle([c[0] - 1, c[1] - 1, c[0], c[1]], fill=col + (255,))
    return im


frames = [frame(f) for f in F]
sheet = Image.new('RGBA', (64 * len(F), 64), (0, 0, 0, 0))
for i, fr in enumerate(frames): sheet.paste(fr, (64 * i, 0))
sheet.save('01_rough/shared_hammer_s_rough_sheet.png')
S = 4
ghost = Image.open('../05_hammer_idle_4dir/02_final/boss_servant19_hammer_idle_south.png').convert('RGBA')


def guide(i, fr):
    n = i + 1; bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255))
    if n in (1, len(F)):
        g = ghost.copy(); g.putalpha(g.getchannel('A').point(lambda a: 70 if a else 0)); bg.alpha_composite(g)
    bg.alpha_composite(fr)
    b = bg.resize((256, 256), Image.NEAREST); d = ImageDraw.Draw(b)
    d.rectangle([16, 16, 239, 239], outline=(110, 110, 110)); d.line([(0, 224), (256, 224)], fill=(60, 140, 255)); d.line([(128, 0), (128, 256)], fill=(60, 140, 255))
    d.line([(0, 18 * S), (256, 18 * S)], fill=(90, 90, 140))                       # 정지 후드 위끝(y18) 기준선
    cx, cy = CONTACT; d.ellipse([cx * S - 6, cy * S - 6, cx * S + 6, cy * S + 6], outline=(255, 40, 40) if n >= 7 else (120, 60, 60), width=2)
    d.text((4, 3), 'f%d %s' % (n, F[i]['lab']), fill=(255, 255, 0) if n in EV else (230, 230, 230)); return b


gs = [guide(i, fr) for i, fr in enumerate(frames)]
row = Image.new('RGBA', (256 * 6, 512), (30, 30, 36, 255))
for i, g in enumerate(gs): row.paste(g, ((i % 6) * 256, (i // 6) * 256))
row.save('01_rough/shared_hammer_s_rough_frames_x4.png')
ks = Image.new('RGBA', (256 * 4, 256), (30, 30, 36, 255))
for j, n in enumerate(EV): ks.paste(gs[n - 1], (j * 256, 0))
ks.save('01_rough/shared_hammer_s_rough_events_x4.png')
gs[0].save('01_rough/shared_hammer_s_rough_12fps_x4.gif', save_all=True, append_images=gs[1:], duration=[83] * (len(F) - 1) + [583], loop=0, disposal=2)
bb = [fr.getbbox() for fr in frames]
print('ok', sheet.size, 'extent', min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb) - 1, max(b[3] for b in bb) - 1)
