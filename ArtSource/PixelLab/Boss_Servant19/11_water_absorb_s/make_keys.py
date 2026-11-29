# 물 흡수 남쪽 도트 키 포즈 (2026-11-24 타이밍 승인 후). f5 넓은 면 접촉, f7 누르기.
# 석판 파쇄 v2와 같은 몸(06_unified rebuild.frame3: 망토·몸통 함께 이동, 다리가 높이 흡수, 팔뚝에 이어진 손)
# + 같은 망토(10_cape_curve: 왼쪽 좁게·초승달 없음·흔적 정리). 망치 머리는 승인 정지 머리 무늬로 '쐐기 왼쪽, 넓은 면 아래' 방향을 그림.
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '07_slab_smash_s')


def load_defs(path, stop):
    src = open(path, encoding='utf-8').read(); src = src[:src.index(stop)]
    cwd = os.getcwd(); os.chdir(os.path.dirname(path))
    ns = {'__file__': path}; exec(compile(src, path, 'exec'), ns); os.chdir(cwd); return ns


R = load_defs(os.path.join(A, '06_unified', 'rebuild.py'), 'V = lambda')
K = load_defs(os.path.join(A, '10_cape_curve', 'cape_curve.py'), 'PLAN =')
os.chdir(HERE); os.makedirs('02_keypose', exist_ok=True)
idle = Image.open(os.path.join(HERE, '..', '05_hammer_idle_4dir', '02_final', 'boss_servant19_hammer_idle_south.png')).convert('RGBA')
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
D, E, LT, MID, HI = C('342026'), C('442d2c'), C('75665b'), C('8e8179'), C('c3ae8c')


def head_down(x0, ybot):
    """넓은 면이 아래·쐐기 왼쪽. 블록 8px(x0~x0+7): 윗면 2행(밝게, 저시점에서 보임) + 앞면 5행(승인 머리 무늬) + 아래 접촉면 1행(어둡게).
    쐐기 3px는 블록 왼쪽에서 가늘어짐. 아래끝 = ybot."""
    im = R['blank'](); p = im.load()
    top = ybot - 7
    for x in range(x0, x0 + 8):
        p[x, top] = LT; p[x, top + 1] = MID if x < x0 + 6 else HI
    im.alpha_composite(idle.crop((24, 19, 32, 24)), (x0, top + 2))      # 앞면 무늬 8×5
    for x in range(x0, x0 + 8): p[x, ybot] = D if x < x0 + 7 else E      # 넓은 면(바닥에 닿는 면)
    for y in range(top, ybot + 1): p[x0 + 7, y] = MID if top + 1 < y < ybot else p[x0 + 7, y]
    for dx, ys in ((1, range(top + 2, ybot)), (2, range(top + 3, ybot - 1)), (3, range(top + 4, ybot - 2))):  # 쐐기
        for y in ys: p[x0 - dx, y] = MID if y == ys.start else D
    return im


def head_contact(x0, ybot):
    # 11/24 사용자 'f5~f9 넓은 면이 바닥에 닿는 형태 정리': 아래 2행을 곧은 평면으로(쐐기가 아래 모서리를 깎지 않게),
    # 바닥 접촉면은 블록보다 양옆 1px 넓은 어두운 한 줄 = 넓은 면이 바닥에 눌려 붙은 모양. 쐐기는 블록 위쪽 절반에서 왼쪽으로.
    im = R['blank'](); p = im.load(); top = ybot - 7
    for x in range(x0, x0 + 8):
        p[x, top] = LT; p[x, top + 1] = MID if x < x0 + 6 else HI
    im.alpha_composite(idle.crop((24, 19, 32, 24)), (x0, top + 2))        # 앞면 무늬 5행 (top+2 ~ top+6)
    for y in range(top + 1, ybot): p[x0 + 7, y] = MID                      # 오른쪽(빛) 모서리
    # 11/24 사용자 '접촉면만 지워줘(나중에 지형 변화로)': 바닥 접촉면 줄(ybot)은 그리지 않음 — 블록 아래끝은 ybot-1
    for dx, ys in ((1, range(top + 1, top + 6)), (2, range(top + 2, top + 5)), (3, range(top + 3, top + 4))):   # 쐐기(가운데 top+3)
        for y in ys: p[x0 - dx, y] = MID if y == ys.start else D
    return im


V = lambda x, y0, y1: [(x, y) for y in range(y0, y1 + 1)]
HEAD = head_down(31, 58)            # 블록 x31~38, 쐐기 x28~30, 아래끝 y58 (밑그림 접촉점 35,58)
# v2: v1은 자루가 바지색에 묻히고 팔이 가슴을 덮어 맨몸처럼 보임 → 손을 가슴 위(원화처럼 자루 위쪽)에 겹쳐 잡고,
# 자루는 오른쪽 줄을 밝은 감김 띠색(a89079·8e8179)으로 해서 바지 위에서도 보이게 함
def haft_light(p, pts):
    for i, (x, y) in enumerate(pts):
        p[x, y] = D; p[x + 1, y] = C('a89079') if i % 3 else C('8e8179')


R['haft'] = haft_light


def frame_adapt(dy, head, haft_pts, arms, hands):
    # 자루 대비: 밑이 밝은 상의면 어두운 자루(342026·442d2c), 밑이 어두운 바지면 밝은 자루(8e8179·a89079)
    out = R['shift_body'](dy); p = out.load()
    for i, (x, y) in enumerate(haft_pts):
        lum = sum(p[x, y][:3]) / 3 if p[x, y][3] else 0
        if lum > 120: p[x, y] = D; p[x + 1, y] = E
        else: p[x, y] = C('75665b'); p[x + 1, y] = C('a89079') if i % 3 else C('8e8179')
    out.alpha_composite(head)
    ap = R['blank'](); q = ap.load()
    for a, b, side in arms: R['arm3'](q, a, b, side)
    for h in hands: R['hand3'](q, *h)
    out.alpha_composite(ap)
    return out


R['frame3'] = frame_adapt
KEYS = {
    # f5 접촉: 몸 +2, 두 손이 자루 위에 겹쳐 잡음(원화 오른쪽 패널), 자루 x34~35 세로
    5: dict(dy=2, haft=V(34, 31, 50), arms=[((32, 32), (33, 33), -1), ((41, 32), (37, 35), 1)], hands=[(33, 32), (33, 35)], lift=0),
    # f7 누르기: 몸 +3, 어깨를 1px 더 낮춰 팔이 짧게 굽음, 손도 1px 아래, 망토 끝 2px 늦게 처짐
    # 유지 구간(11/24 키 포즈 승인 후, 같은 규칙으로 로컬): f6 = f5→f7 사이, f8 = 버팀(망토 끝 1px만 처짐), f9 = 힘 풀기 시작
    6: dict(dy=3, haft=V(34, 32, 50), arms=[((32, 33), (33, 34), -1), ((41, 33), (37, 36), 1)], hands=[(33, 33), (33, 36)], lift=-1),
    8: dict(dy=3, haft=V(34, 33, 50), arms=[((32, 34), (33, 35), -1), ((41, 34), (37, 37), 1)], hands=[(33, 34), (33, 37)], lift=-1),
    9: dict(dy=2, haft=V(34, 31, 50), arms=[((32, 32), (33, 33), -1), ((41, 32), (37, 35), 1)], hands=[(33, 32), (33, 35)], lift=0),
    7: dict(dy=3, haft=V(34, 33, 50), arms=[((32, 34), (33, 35), -1), ((41, 34), (37, 37), 1)], hands=[(33, 34), (33, 37)], lift=-2),
}
# f2~f4 (11/24 사용자: pixminimax 정지→접촉이 망치를 머리 위로 들어 실패 → 로컬 합성). 망치 머리는 허리 높이 이하.
# f2 = 망치를 몸 앞으로 끌어오며 기울임(머리가 옆으로 누움, 쐐기 왼쪽 위), f3 = 넓은 면이 아래로 돌아 허리 아래, f4 = 웅덩이 위로 내림
TILT = R['blank'](); TILT.alpha_composite(idle.crop((24, 17, 32, 25)).rotate(90), (24, 33))   # 머리 x24~31·y33~40, 쐐기 왼쪽
KEYS_TURN = {
    2: dict(dy=0, head=TILT, haft=[(32, 36), (33, 36), (34, 35), (35, 35), (36, 34)],
            arms=[((32, 31), (33, 34), -1), ((41, 31), (37, 34), 1)], hands=[(33, 33), (34, 35)], lift=0),
    3: dict(dy=1, head=head_down(31, 50), haft=V(34, 31, 42), arms=[((32, 32), (33, 33), -1), ((41, 32), (37, 35), 1)], hands=[(33, 32), (33, 35)], lift=1),
    4: dict(dy=1, head=head_down(31, 54), haft=V(34, 31, 46), arms=[((32, 32), (33, 33), -1), ((41, 32), (37, 35), 1)], hands=[(33, 32), (33, 35)], lift=1),
}
out = {}
for k, s2 in KEYS_TURN.items():
    im = R['frame3'](s2['dy'], s2['head'], s2['haft'], s2['arms'], s2['hands'])
    im, _ = K['recape'](im, s2['lift'], 0); K['hide_moon'](im)
    im.save('02_keypose/turn_f%02d.png' % k); out[k] = im
HEADC = head_contact(31, 58)
for k, s in KEYS.items():
    im = R['frame3'](s['dy'], HEADC, s['haft'], s['arms'], s['hands'])
    im, _ = K['recape'](im, s['lift'], 0)
    K['hide_moon'](im)
    for x in range(64):                       # 접촉면 줄을 지운 뒤 y58에 남은 외딴 점(바지 그늘 1px) 제거
        if im.getpixel((x, 58))[3]: im.putpixel((x, 58), (0, 0, 0, 0))
    im.save('02_keypose/key_f%02d.png' % k); out[k] = im

# 비교: 승인 정지 · f5 접촉 · f7 누르기 · A 석판 파쇄 f9(낮은 자세, 체중 비교)
A9 = Image.open(os.path.join(A, '08_final', 'boss_servant19_slab_smash_s.png')).crop((64 * 8, 0, 64 * 9, 64))
items = [('idle', idle), ('f5 contact', out[5]), ('f7 press', out[7]), ('A f9 (ref)', A9)]
S = 6; W = 64 * S
sheet = Image.new('RGBA', (W * 4, W + 20), (46, 48, 58, 255)); d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(items):
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(im.convert('RGBA'))
    b = bg.resize((W, W), Image.NEAREST); dd = ImageDraw.Draw(b)
    dd.line([(0, 56 * S), (W, 56 * S)], fill=(60, 140, 255)); dd.line([(32 * S, 0), (32 * S, W)], fill=(60, 140, 255))
    sheet.paste(b, (i * W, 20)); d.text((i * W + 4, 4), n, fill='yellow' if 'f' in n[:2] else 'white')
sheet.save('02_keypose/keyposes_compare_x6.png')
ref = {q[:3] for q in idle.get_flattened_data() if q[3]}
for k, im in out.items():
    c = {q[:3] for q in im.get_flattened_data() if q[3]}; x0, y0, x1, y1 = im.getbbox()
    print('f%d colors %d outside %d alpha %s margin L%d R%d T%d B%d' % (k, len(c), len(c - ref), sorted(set(im.getchannel('A').get_flattened_data())), x0, 64 - x1, y0, 64 - y1))
