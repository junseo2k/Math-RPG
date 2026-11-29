# f6~f10 망토 곡선 (2026-11-23 사용자: "망토 흔들림이 어색해" → 로컬 망토 곡선)
# 몸·팔·망치(망토색이 아닌 픽셀)는 각 장 그대로. 망토(청색 4색+초승달)만 지우고,
# 승인 정지 망토층(06_unified CAPEL)을 그 장의 후드 위치로 옮긴 뒤 어깨선 아래를 들어 올리고(lift) 양옆으로 벌려(spread) 깐다.
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
R = '..'
U = os.path.join(R, '06_unified')
src = open(os.path.join(U, 'rebuild.py'), encoding='utf-8').read()
src = src[:src.index('V = lambda')]
os.chdir(U); ns = {'__file__': os.path.join(U, 'rebuild.py')}; exec(compile(src, 'rebuild_defs', 'exec'), ns); os.chdir(HERE)
CAPEL, blank, move = ns['CAPEL'], ns['blank'], ns['move']
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
CAPE = {C(h) for h in ('291f31', '292749', '2e3463', '3a4375', 'c6b8ae')}
DARK = C('161218')
CAPE4 = {C(h) for h in ('291f31', '292749', '2e3463', '3a4375')}


def trim_left(layer):
    # 11/23 사용자 '망토 이제 튀어나올 필요 없으니 줄여줘': 초승달 자리였던 왼쪽 아래 불룩한 부분을 잘라
    # 오른쪽 망토와 비슷하게 몸 가까이 떨어지게 함. 경계 x = 29(어깨~y35) → 27(y50). 잘린 줄의 새 왼쪽 끝은 원래 그 줄 바깥 끝 색
    p = layer.load(); n = 0
    for y in range(64):
        bx = 29 if y <= 35 else 29 - round((y - 35) * 2 / 15)
        xs = [x for x in range(64) if p[x, y][3] and x < 34]
        if not xs or min(xs) >= bx: continue
        edge = p[min(xs), y]
        for x in xs:
            if x < bx: p[x, y] = (0, 0, 0, 0); n += 1
        if p[bx, y][3]: p[bx, y] = edge
    return n
P = os.path.join(R, '07_pmm', 'frames', 'f%02d.png')
F6 = os.path.join(R, '09_f6_fix', 'boss_servant19_slab_smash_s_f06.png')
SHOULDER, HEM = 30, 51            # 승인 정지(dy 0) 기준 어깨선·망토 아래끝


def hood_pos(im):
    p = im.load()
    top = min(y for x in range(28, 46) for y in range(40) if p[x, y][3] and p[x, y][:3] in CAPE)
    xs = [x for x in range(64) for y in range(12, 34) if p[x, y][3] and p[x, y][:3] == DARK]
    return top, (sum(xs) / len(xs) if xs else 36.5)


print('trimmed', trim_left(CAPEL))


def fix_dark_trace(layer):
    # 11/23 사용자 '왼쪽 망토 겉에 진한 색(이전 흔적)': 지운 자루 그림자였던 가장 어두운 망토색(291f31)이
    # 망토 겉(x<=31, y36~50)에 세로로 남음 → 주변 망토색(가장 어두운 색 제외) 다수결로. x32 접힘선은 원래 음영이라 유지
    from collections import Counter
    p = layer.load(); D1 = C('291f31'); n = 0
    pts = [(x, y) for y in range(36, 51) for x in range(16, 32) if p[x, y][3] and p[x, y][:3] == D1]
    for x, y in pts:
        nb = [p[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if p[x + dx, y + dy][3] and p[x + dx, y + dy][:3] in CAPE4 and p[x + dx, y + dy][:3] != D1]
        if nb: p[x, y] = Counter(nb).most_common(1)[0][0]; n += 1
    return n
print('dark trace fixed', fix_dark_trace(CAPEL))


def flatten_trace_block(layer):
    # 11/23 2차: 팔·자루를 지운 자리를 채운 어두운 덩어리(292749·291f31, x26~31·y34~45)가 망토 겉에 남음.
    # 승인 정지의 왼쪽 망토 겉은 2e3463·3a4375 위주 → 이 범위의 두 어두운 색을 2e3463으로. x32 접힘선은 유지
    p = layer.load(); n = 0
    for y in range(34, 46):
        for x in range(26, 32):
            if p[x, y][3] and p[x, y][:3] in (C('292749'), C('291f31')):
                p[x, y] = C('2e3463') + (255,); n += 1
    return n


print('trace block flattened', flatten_trace_block(CAPEL))
I_TOP, I_CX = hood_pos(Image.open(os.path.join(R, '00_ref', 'south_neutral_approved.png')).convert('RGBA'))


def cape_layer(dx, dy, lift, spread):
    base = move(CAPEL, dx, dy); bp = base.load()
    out = blank(); o = out.load()
    ys, he = SHOULDER + dy, HEM + dy
    cx = I_CX + dx
    k = (he - ys) / (he - ys - lift)            # 들어 올리면 어깨 아래가 짧아짐(아래끝이 lift만큼 올라감)
    for y in range(64):
        for x in range(64):
            if y <= ys:
                sx, sy = x, y
            else:
                t = min(1.0, (y - ys) / (he - ys - lift)) if he - ys - lift > 0 else 1
                sy = round(ys + (y - ys) * k)
                off = spread * t
                sx = round(x - off) if x >= cx else round(x + off)
            if 0 <= sx < 64 and 0 <= sy < 64 and bp[sx, sy][3]:
                o[x, y] = bp[sx, sy]
    return out


def recape(im, lift, spread):
    top, hx = hood_pos(im)
    dx, dy = round(hx - I_CX), top - I_TOP
    body = im.copy(); p = body.load()
    for y in range(64):
        for x in range(64):
            if p[x, y][3] and p[x, y][:3] in CAPE: p[x, y] = (0, 0, 0, 0)
    out = cape_layer(dx, dy, lift, spread); out.alpha_composite(body)
    despeckle(out, 6)      # 지운 옛 망토에 붙어 있던 안감·먼지 조각(6px 이하 덩어리) 제거
    return out, (dx, dy)


def despeckle(im, n):
    p = im.load(); seen = set()
    for y in range(64):
        for x in range(64):
            if p[x, y][3] and (x, y) not in seen:
                comp = [(x, y)]; seen.add((x, y)); i = 0
                while i < len(comp):
                    cx, cy = comp[i]; i += 1
                    for ddx in (-1, 0, 1):
                        for ddy in (-1, 0, 1):
                            q = (cx + ddx, cy + ddy)
                            if 0 <= q[0] < 64 and 0 <= q[1] < 64 and q not in seen and p[q][3]:
                                seen.add(q); comp.append(q)
                if len(comp) <= n:
                    for q in comp: p[q] = (0, 0, 0, 0)


BROWN = {C(h) for h in ('342026', '442d2c', '5a433b', '7e5744', '96775e', 'a89079')}


def clean_dash(im):
    # 11/23 사용자 '망토 뒤에 손잡이가 남았나?': 승인 정지에서 팔을 지울 때 남은 갈색 조각(망토 사이 1~2px)을 망토색으로.
    # 망토 왼쪽(x<=31)에서 왼쪽 이웃이 망토이고 오른쪽 2px 안에 망토가 있는 갈색만 바꿈. 망치·다리 윤곽은 그대로
    p = im.load(); n = 0
    for y in range(30, 60):
        for x in range(1, 32):
            q = p[x, y]
            if q[3] and q[:3] in BROWN and p[x - 1, y][:3] in CAPE and p[x - 1, y][3]:
                right = [p[x + d, y] for d in (1, 2) if x + d < 64]
                if any(r[3] and r[:3] in CAPE for r in right):
                    p[x, y] = p[x - 1, y]; n += 1
    return n


MOONC = C('c6b8ae')
CAPE4 = {C(h) for h in ('291f31', '292749', '2e3463', '3a4375')}


def hide_moon(im):
    # 11/23 사용자: 초승달은 망토 뒷면 문양 → 남쪽에서는 숨김. 망토 왼쪽(x<=33)의 초승달색을 주변 망토색으로 메움(가까운 이웃 다수결, 반복)
    from collections import Counter
    p = im.load(); todo = {(x, y) for y in range(64) for x in range(34) if p[x, y][3] and p[x, y][:3] == MOONC}
    n = len(todo)
    while todo:
        done = set()
        for x, y in todo:
            nb = [p[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
                  if 0 <= x + dx < 64 and 0 <= y + dy < 64 and (x + dx, y + dy) not in todo and p[x + dx, y + dy][3] and p[x + dx, y + dy][:3] in CAPE4]
            if nb:
                p[x, y] = Counter(nb).most_common(1)[0][0]; done.add((x, y))
        if not done: break
        todo -= done
    return n


PLAN = {1: (0, 0), 5: (0, 0), 12: (0, 0), 13: (0, 0), 2: (0, 0), 3: (0, 0), 4: (0, 0), 6: (2, 0), 7: (5, 3), 8: (3, 1), 9: (-1, 0), 10: (0, 0), 11: (0, 0)}  # 11/23 f2~f4·f11도 생성본 망토 속 띠 때문에 같은 망토로   # 장: (들림 px, 벌어짐 px)
os.makedirs('frames', exist_ok=True)
fr = {}
for k in range(1, 14):
    im = Image.open(F6 if k == 6 else P % k).convert('RGBA')
    if k in PLAN:
        im, d = recape(im, *PLAN[k]); print('f%d dx,dy %s lift/spread %s' % (k, d, PLAN[k]))
    if 3 <= k <= 9: print('f%d haft-dash fixed %d' % (k, clean_dash(im)))
    print('f%d moon removed %d' % (k, hide_moon(im)))
    fr[k] = im; im.save('frames/f%02d.png' % k)
sheet = Image.new('RGBA', (64 * 13, 64), (0, 0, 0, 0))
for k in range(1, 14): sheet.paste(fr[k], (64 * (k - 1), 0))
sheet.save('slab_smash_s_cape_sheet.png')
# 미리보기: 12fps GIF + f4~f11 망토 실루엣
gs = []
for k in range(1, 14):
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(fr[k])
    b = bg.resize((256, 256), Image.NEAREST); ImageDraw.Draw(b).text((4, 3), 'f%d' % k, fill=(255, 255, 0) if k in PLAN else (230, 230, 230)); gs.append(b)
gs[0].save('slab_smash_s_cape_12fps_x4.gif', save_all=True, append_images=gs[1:], duration=[83] * 12 + [583], loop=0, disposal=2)
S = 5; W = 64 * S
out = Image.new('RGBA', (W * 8, W * 2 + 40), (46, 48, 58, 255)); d = ImageDraw.Draw(out)
for i, k in enumerate(range(4, 12)):
    im = fr[k]; bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(im); out.paste(bg.resize((W, W), Image.NEAREST), (i * W, 20))
    m = Image.new('RGBA', (64, 64), (30, 30, 36, 255)); p = im.load(); mp = m.load(); xs = []; ys = []
    for y in range(64):
        for x in range(64):
            if p[x, y][3] and p[x, y][:3] in CAPE: mp[x, y] = (90, 110, 220, 255); xs.append(x); ys.append(y)
    out.paste(m.resize((W, W), Image.NEAREST), (i * W, W + 40))
    d.text((i * W + 4, 4), 'f%d' % k, fill='yellow' if k in PLAN else 'white')
    d.text((i * W + 4, W + 24), 'cape x%d-%d y%d-%d n%d' % (min(xs), max(xs), min(ys), max(ys), len(xs)), fill='white')
out.save('cape_seq_after_x5.png')
ref = {q[:3] for q in fr[1].get_flattened_data() if q[3]}
allc = set(); al = set()
for k in fr: allc |= {q[:3] for q in fr[k].get_flattened_data() if q[3]}; al |= set(fr[k].getchannel('A').get_flattened_data())
print('colors', len(allc), 'outside', len(allc - ref), 'alpha', sorted(al))
for k in fr:
    x0, y0, x1, y1 = fr[k].getbbox(); print('f%d L%d R%d T%d B%d' % (k, x0, 64 - x1, y0, 64 - y1), end=' | ')
