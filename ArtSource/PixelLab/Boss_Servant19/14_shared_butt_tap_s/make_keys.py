# 공용 모션 v2(자루 끝 찍기) 남쪽 키 포즈 (2026-11-24 밑그림 승인 후). f2 보조 손 뗌, f4 자루 끝 최고점, f5 자루 끝 접촉 + 유지 f6~f8.
# 몸·망토·회색 망치·손 그리기는 12_shared_hammer_s/make_keys.py와 같은 함수(승인 정지 기준)를 그대로 씀. 망치는 승인 정지의 머리·자루를 수직 그대로 위아래로만.
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
P12 = os.path.join(HERE, '..', '12_shared_hammer_s', 'make_keys.py')
src = open(P12, encoding='utf-8').read(); src = src[:src.index('KEYS = {')]
ns = {'__file__': P12}; exec(compile(src, P12, 'exec'), ns)
os.chdir(HERE); os.makedirs('02_keypose', exist_ok=True)
# 세운 망치는 승인 자루 색 그대로(몸 위를 지나는 자루용 밝은 줄 바꾸기는 끔)
_h = ns['hammer']; ns['hammer'] = lambda *a, **k: _h(*a, **dict(k, adapt=False))
pose, idle = ns['pose'], Image.open(os.path.join(HERE, '..', '05_hammer_idle_4dir', '02_final', 'boss_servant19_hammer_idle_south.png')).convert('RGBA')


def ham(up):                     # 망치 전체를 up px 위로: 머리 (24,17-up), 자루 x27~28 y25-up ~ 55-up
    return ((24, 17 - up), (27, 25 - up), (27, 55 - up))


AUX = lambda dy, y: dict(aux_arm=((41, 31 + dy), (42, y - 1)), aux_hand=(42, y))
KEYS = {
    2: dict(dy=0, ham=ham(0), main_arm=((31, 31), (29, 31)), main_hand=(27, 30), lift=0, **AUX(0, 40)),           # 보조 손 뗌
    4: dict(dy=-1, ham=ham(4), main_arm=((31, 30), (29, 27)), main_hand=(27, 26), lift=1, **AUX(-1, 39)),         # 자루 끝 최고점(바닥에서 4px)
    5: dict(dy=1, ham=ham(0), main_arm=((31, 33), (29, 31)), main_hand=(27, 30), lift=-1, **AUX(1, 41)),          # 자루 끝 접촉, 어깨·무릎 1px
    6: dict(dy=2, ham=ham(0), main_arm=((31, 34), (29, 31)), main_hand=(27, 30), lift=-1, **AUX(2, 42)),          # 한 번 더 내려앉음
    7: dict(dy=2, ham=ham(0), main_arm=((31, 34), (29, 31)), main_hand=(27, 30), lift=1, **AUX(2, 42)),           # 유지, 망토 끝 지연
    8: dict(dy=1, ham=ham(0), main_arm=((31, 33), (29, 31)), main_hand=(27, 30), lift=0, **AUX(1, 41)),           # 유지, 일어나기 시작
    # 11/24 사용자 '준비·마침이 너무 빠름 → 패턴 전조와 끝을 늘림': 천천히 들기 2장 + 최고점 버팀 1장 + 복귀 중간 2장 (로컬)
    'lift2': dict(dy=0, ham=ham(2), main_arm=((31, 31), (29, 29)), main_hand=(27, 28), lift=0, **AUX(0, 40)),
    'lift3': dict(dy=-1, ham=ham(3), main_arm=((31, 30), (29, 28)), main_hand=(27, 27), lift=1, **AUX(-1, 39)),
    'peak_hold': dict(dy=-1, ham=ham(4), main_arm=((31, 30), (29, 27)), main_hand=(27, 26), lift=0, **AUX(-1, 39)),
    'rise': dict(dy=0, ham=ham(0), main_arm=((31, 31), (29, 31)), main_hand=(27, 30), lift=0, **AUX(0, 40)),
    'aux_back': dict(dy=0, ham=ham(0), main_arm=((31, 31), (29, 31)), main_hand=(27, 30), lift=0, aux_arm=((41, 31), (38, 37)), aux_hand=(36, 37)),
}
out = {}
for k, s in KEYS.items():
    im = pose(s['dy'], s['ham'], s['main_arm'], s['main_hand'], s['aux_arm'], s['aux_hand'], s['lift'])
    im.save('02_keypose/key_%s.png' % (('f%02d' % k) if isinstance(k, int) else k)); out[k] = im
items = [('f1 idle', idle), ('f2 RELEASE', out[2]), ('f4 PEAK', out[4]), ('f5 CONTACT', out[5])]
S = 6; W = 64 * S
sheet = Image.new('RGBA', (W * 4, W + 20), (96, 90, 84, 255)); d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(items):
    bg = Image.new('RGBA', (64, 64), (96, 90, 84, 255)); bg.alpha_composite(im)
    b = bg.resize((W, W), Image.NEAREST); dd = ImageDraw.Draw(b)
    dd.line([(0, 56 * S), (W, 56 * S)], fill=(60, 140, 255)); dd.line([(32 * S, 0), (32 * S, W)], fill=(60, 140, 255))
    dd.ellipse([28 * S - 5, 55 * S - 5, 28 * S + 8, 55 * S + 8], outline=(255, 40, 40), width=2)
    sheet.paste(b, (i * W, 20)); d.text((i * W + 4, 4), n, fill='yellow')
sheet.save('02_keypose/keyposes_compare_x6.png')
ref = {q[:3] for q in idle.get_flattened_data() if q[3]}
for k, im in out.items():
    c = {q[:3] for q in im.get_flattened_data() if q[3]}; x0, y0, x1, y1 = im.getbbox(); p = im.load()
    butt = max(y for y in range(64) if p[27, y][3])
    print('%s colors %d outside %d alpha %s margin L%d T%d B%d butt y%d' % (k, len(c), len(c - ref), sorted(set(im.getchannel('A').get_flattened_data())), x0, y0, 64 - y1, butt))
