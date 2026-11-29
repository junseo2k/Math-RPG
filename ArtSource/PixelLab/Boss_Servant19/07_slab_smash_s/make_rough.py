# 남쪽 석판 파쇄 타이밍 밑그림 (도형). 13프레임(11/23 12→13), 12fps, 64x64, 피벗 (32,56).
# 좌표는 화면 기준(+X 오른쪽, +Y 아래). 손 A = 망치 머리 쪽 손, B = 자루 아래쪽 손.
from PIL import Image, ImageDraw
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('01_rough', exist_ok=True)

HOOD, BODY, LEG = (58, 67, 117), (150, 120, 94), (90, 67, 59)
ARM_A, ARM_B = (230, 120, 90), (120, 200, 230)
HAFT, HEAD, WEDGE = (110, 75, 50), (150, 150, 150), (255, 215, 0)
FLOOR_Y, CONTACT = 56, (36, 58)

# 프레임: dy(몸 내려감), 손A, 손B, 머리 중심, 머리 크기(w,h), 쐐기 방향(up/down), 자루 끝(머리 반대쪽)
F = [
    # f1 남쪽 중립 (승인 정지와 같은 위치)
    dict(dy=0, A=(27, 30), B=(28, 37), P=(27.5, 20.5), sz=(8, 7), wedge='up', butt=(27.5, 55)),
    # f2~f4 들어 올리기
    dict(dy=0, A=(31, 27), B=(32, 32), P=(30, 14), sz=(8, 7), wedge='up', butt=(32, 44)),
    dict(dy=-1, A=(34, 20), B=(34, 25), P=(34, 9), sz=(8, 6), wedge='down', butt=(34, 33)),
    dict(dy=-2, A=(36, 15), B=(36, 19), P=(36, 7), sz=(8, 6), wedge='down', butt=(36, 25)),
    # f5~f6 머리 위 예고 유지
    dict(dy=-2, A=(36, 14), B=(36, 18), P=(36, 7), sz=(8, 6), wedge='down', butt=(36, 23)),
    dict(dy=-2, A=(36, 14), B=(36, 18), P=(36, 7), sz=(8, 6), wedge='down', butt=(36, 23)),
    # f7 빠른 내려치기
    dict(dy=1, A=(36, 32), B=(36, 36), P=(36, 44), sz=(9, 7), wedge='down', butt=(36, 28)),
    # f8 쐐기-바닥 첫 접촉 (석판 파편 시작)
    dict(dy=3, A=(36, 40), B=(36, 44), P=(36, 52), sz=(9, 7), wedge='down', butt=(36, 34)),
    # f9 타격 직후 낮은 자세
    dict(dy=4, A=(36, 41), B=(36, 45), P=(36, 52), sz=(9, 7), wedge='down', butt=(36, 35)),
    # f10~f13 거두고 복귀 (2026-11-23 사용자: 망치 뒤집기에 1장 추가, 12→13장)
    dict(dy=2, A=(34, 37), B=(35, 41), P=(33, 47), sz=(9, 7), wedge='down', butt=(35, 30)),
    # f11 새 장: 망치가 왼쪽 옆으로 누우며 도는 중간, 쐐기는 바깥(왼쪽)
    dict(dy=1, A=(30, 35), B=(34, 37), P=(24, 34), sz=(7, 8), wedge='left', butt=(40, 38)),
    dict(dy=1, A=(28, 31), B=(29, 38), P=(28, 24), sz=(8, 7), wedge='up', butt=(28.5, 52)),
    dict(dy=0, A=(27, 30), B=(28, 37), P=(27.5, 20.5), sz=(8, 7), wedge='up', butt=(27.5, 55)),
]
HIT = 8  # 1부터 센 접촉 프레임


def frame(f):
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dy = f['dy']
    # 다리: 발 고정(y55), 엉덩이만 dy만큼 내려가고 무릎이 바깥으로 굽음
    for hx, fx, kx in ((34, 33, 33 - max(dy, 0) // 2), (39, 40, 40 + max(dy, 0) // 2)):
        d.line([(hx, 48 + dy), (kx, 52 + dy // 2), (fx, 55)], fill=LEG + (255,), width=2)
    d.rectangle([30, 28 + dy, 43, 48 + dy], fill=BODY + (255,))          # 몸통
    d.ellipse([31, 17 + dy, 42, 27 + dy], fill=HOOD + (255,))            # 후드
    d.ellipse([34, 20 + dy, 39, 26 + dy], fill=(22, 18, 24, 255))        # 후드 안쪽
    over = f['P'][1] < f['A'][1]  # 머리가 손보다 위 = 자루는 머리→손→끝
    d.line([f['P'], f['butt']], fill=HAFT + (255,), width=2)             # 자루
    w, h = f['sz']; px, py = f['P']
    d.rectangle([px - w / 2, py - h / 2, px + w / 2 - 1, py + h / 2 - 1], fill=HEAD + (255,))
    if f['wedge'] == 'up':
        d.polygon([(px - 2, py - h / 2), (px + 1, py - h / 2), (px - 0.5, py - h / 2 - 2)], fill=WEDGE + (255,))
    elif f['wedge'] == 'left':
        d.polygon([(px - w / 2, py - 2), (px - w / 2, py + 1), (px - w / 2 - 3, py - 0.5)], fill=WEDGE + (255,))
    else:
        d.polygon([(px - 3, py + h / 2 - 1), (px + 2, py + h / 2 - 1), (px - 0.5, py + h / 2 + 3)], fill=WEDGE + (255,))
    # 팔: 어깨 → 손 (A 주황, B 하늘)
    d.line([(32, 29 + dy), f['A']], fill=ARM_A + (255,), width=2)
    d.line([(41, 29 + dy), f['B']], fill=ARM_B + (255,), width=2)
    for c, col in ((f['A'], ARM_A), (f['B'], ARM_B)):
        d.rectangle([c[0] - 1, c[1] - 1, c[0], c[1]], fill=col + (255,))
    return im


frames = [frame(f) for f in F]
sheet = Image.new('RGBA', (64 * len(F), 64), (0, 0, 0, 0))
for i, fr in enumerate(frames):
    sheet.paste(fr, (64 * i, 0))
sheet.save('01_rough/slab_smash_s_rough_sheet.png')            # 1배, 간격 0, 패딩 0

# 보조선 미리보기: 바닥선(파랑 y56), 중앙 x32, 피벗, 접촉점(빨강), 4px 여백(회색), 중립 고스트(f1·f12)
S = 4
ghost = Image.open('00_ref/south_neutral_approved.png').convert('RGBA')
LAB = {1: 'idle', 2: 'lift', 3: 'lift', 4: 'lift', 5: 'hold', 6: 'hold', 7: 'smash',
       8: 'CONTACT', 9: 'low', 10: 'recover', 11: 'turn', 12: 'recover', 13: 'idle'}


def guide(i, fr):
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255))
    if i in (0, len(F) - 1):
        g = ghost.copy(); g.putalpha(g.getchannel('A').point(lambda a: 70 if a else 0))
        bg.alpha_composite(g)
    bg.alpha_composite(fr)
    big = bg.resize((64 * S, 64 * S), Image.NEAREST)
    d = ImageDraw.Draw(big)
    d.rectangle([0, 0, 64 * S - 1, 64 * S - 1], outline=(90, 90, 90))
    d.rectangle([4 * S, 4 * S, 60 * S - 1, 60 * S - 1], outline=(110, 110, 110))
    d.line([(0, FLOOR_Y * S), (64 * S, FLOOR_Y * S)], fill=(60, 140, 255), width=1)
    d.line([(32 * S, 0), (32 * S, 64 * S)], fill=(60, 140, 255), width=1)
    d.ellipse([32 * S - 3, 56 * S - 3, 32 * S + 3, 56 * S + 3], outline=(60, 140, 255))
    cx, cy = CONTACT
    col = (255, 40, 40) if i + 1 >= HIT else (140, 60, 60)
    d.line([(cx * S - 6, cy * S - 6), (cx * S + 6, cy * S + 6)], fill=col, width=2)
    d.line([(cx * S - 6, cy * S + 6), (cx * S + 6, cy * S - 6)], fill=col, width=2)
    d.text((4, 3), 'f%d %s' % (i + 1, LAB[i + 1]), fill=(255, 255, 0) if i + 1 == HIT else (230, 230, 230))
    return big


gs = [guide(i, fr) for i, fr in enumerate(frames)]
row = Image.new('RGBA', (64 * S * 7, 64 * S * 2))
for i, g in enumerate(gs):
    row.paste(g, ((i % 7) * 64 * S, (i // 7) * 64 * S))
row.save('01_rough/slab_smash_s_rough_frames_guides_x4.png')
# 12fps(83ms) 1회 재생 GIF. 반복 확인용으로 GIF에만 끝에 0.5초 정지 추가(시트에는 없음).
durs = [83] * (len(F) - 1) + [83 + 500]
gs[0].save('01_rough/slab_smash_s_rough_12fps_x4.gif', save_all=True, append_images=gs[1:],
           duration=durs, loop=0, disposal=2)
print('ok', sheet.size, len(frames))
