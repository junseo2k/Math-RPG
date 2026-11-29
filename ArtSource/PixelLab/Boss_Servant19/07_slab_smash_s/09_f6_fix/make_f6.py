# f6 교체 후보 로컬 합성 (2026-11-23 사용자: create_image_pro 탈락 후 "로컬 합성")
# 06_unified/rebuild.py 의 몸·망치·팔 규칙(frame3)을 그대로 씀. 다른 프레임은 건드리지 않음.
# f6: 망치가 빠르게 내려오는 중 — 머리는 얼굴 아래·가슴 높이, 자루는 손에서 f7 접촉점(36,58) 쪽으로, 몸 +1(앞으로 숙임), 발·피벗 고정
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
U = os.path.join(HERE, '..', '06_unified')
src = open(os.path.join(U, 'rebuild.py'), encoding='utf-8').read()
src = src[:src.index('V = lambda')]               # 정의부만 (프레임 저장 부분 제외)
cwd = os.getcwd(); os.chdir(U)
ns = {'__file__': os.path.join(U, 'rebuild.py')}
exec(compile(src, 'rebuild_defs', 'exec'), ns)
os.chdir(HERE)
move, frame3, L4 = ns['move'], ns['frame3'], ns['L4']
V = lambda x, y0, y1: [(x, y) for y in range(y0, y1 + 1)]

# v2: v1은 손이 후드 안(얼굴)을 덮어 얼굴처럼 보임 → 손을 후드 아래(턱·가슴 위)로.
# 손 A y28~29, 손 B y31~32 (x34~37), 자루 y28~34, 머리 f8 위치에서 (0,-11) → 블록 y35~43, 쐐기 끝 y47
f6 = frame3(1, move(L4, 0, -11), V(35, 28, 34),
            [((32, 32), (34, 31), -1), ((41, 31), (37, 29), 1)],
            [(34, 28), (34, 31)])
f6.save('f06_local_v2.png')

# 비교: f5 · 지금 f6 · 새 f6 · f7 (6배, 바닥선 y56·중앙 x32·f7 접촉점)
P = os.path.join(HERE, '..', '07_pmm', 'frames', 'f%02d.png')
items = [('f5', Image.open(P % 5)), ('old f6', Image.open(P % 6)), ('new f6', f6), ('f7', Image.open(P % 7))]
S = 6; W = 64 * S
out = Image.new('RGBA', (W * 4, W + 20), (46, 48, 58, 255)); d = ImageDraw.Draw(out)
for i, (n, im) in enumerate(items):
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(im.convert('RGBA'))
    b = bg.resize((W, W), Image.NEAREST); dd = ImageDraw.Draw(b)
    dd.line([(0, 56 * S), (W, 56 * S)], fill=(60, 140, 255)); dd.line([(32 * S, 0), (32 * S, W)], fill=(60, 140, 255))
    dd.ellipse([36 * S - 5, 58 * S - 5, 36 * S + 5, 58 * S + 5], outline=(255, 40, 40), width=2)
    out.paste(b, (i * W, 20)); d.text((i * W + 4, 4), n, fill='yellow' if n == 'new f6' else 'white')
out.save('f6_compare_x6.png')
# 12fps GIF: 13장 중 f6만 교체
gs = []
for k in range(1, 14):
    im = f6 if k == 6 else Image.open(P % k).convert('RGBA')
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(im)
    b = bg.resize((256, 256), Image.NEAREST); ImageDraw.Draw(b).text((4, 3), 'f%d' % k, fill=(255, 255, 0) if k == 6 else (230, 230, 230)); gs.append(b)
gs[0].save('slab_smash_s_f6new_12fps_x4.gif', save_all=True, append_images=gs[1:], duration=[83] * 12 + [583], loop=0, disposal=2)
ref = {q[:3] for q in Image.open(P % 1).convert('RGBA').get_flattened_data() if q[3]}
c = {q[:3] for q in f6.get_flattened_data() if q[3]}
x0, y0, x1, y1 = f6.getbbox()
print('size', f6.size, 'colors', len(c), 'outside', len(c - ref), 'alpha', sorted(set(f6.getchannel('A').get_flattened_data())),
      'margin L%d R%d T%d B%d' % (x0, 64 - x1, y0, 64 - y1))
