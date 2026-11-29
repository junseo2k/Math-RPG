# 동·북·서: v3 회전본 -> 남쪽 16색으로 매핑 -> 바깥 외곽선 삭제 -> 피벗(32,56) 정수 이동. 남쪽은 승인본 그대로.
# 확대·축소 없음. 출력: 02_final/boss_servant19_hammer_idle_<dir>.png, 비교 시트.
from PIL import Image, ImageDraw

DIRS = ['east', 'north', 'west', 'south']          # 명세 순서 E -> N -> W -> S
RAW = '01_raw/v3/Idle/rotations/{}.png'
REF = '00_ref/south_ref.png'
OUT = '02_final/boss_servant19_hammer_idle_{}.png'
DARK = 0x45  # 남쪽과 같은 외곽선 기준

ref = Image.open(REF).convert('RGBA')
PAL = sorted({c[:3] for c in ref.getdata() if c[3]})

def nearest(c):
    return min(PAL, key=lambda q: sum((a - b) ** 2 for a, b in zip(c, q)))

def to_pal(im):
    im = im.copy(); p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y][3]: p[x, y] = nearest(p[x, y][:3]) + (255,)
    return im

def delete_outline(im):
    # 바깥 어두운 1px 중 밝은 면과 맞닿은 것만 지움 -> 전부 어두운 자루·발은 남음(남쪽 자루 목 끊김 재발 방지)
    im = im.copy(); p = im.load(); w, h = im.size
    solid = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y][3]
    dark = lambda x, y: max(p[x, y][:3]) <= DARK
    n4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    edge = [(x, y) for y in range(h) for x in range(w) if solid(x, y) and dark(x, y)
            and any(not solid(x+a, y+b) for a, b in n4)
            and any(solid(x+a, y+b) and not dark(x+a, y+b) for a, b in n4)]
    # 지워서 조각이 늘어나면 되돌림(1차 시도에서 자루·발이 6~7조각으로 끊김, 11/23)
    base = pieces(im)
    for xy in edge:
        keep = p[xy]; p[xy] = (0, 0, 0, 0)
        if pieces(im) > base: p[xy] = keep
    return im

def pieces(im):
    p = im.load(); w, h = im.size; seen = set(); n = 0
    for y in range(h):
        for x in range(w):
            if p[x, y][3] and (x, y) not in seen:
                n += 1; st = [(x, y)]; seen.add((x, y))
                while st:
                    a, b = st.pop()
                    for i in (-1, 0, 1):
                        for j in (-1, 0, 1):
                            q = (a + i, b + j)
                            if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and p[q][3]:
                                seen.add(q); st.append(q)
    return n

def place(im):
    x0, y0, x1, y1 = im.getbbox()
    c = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    c.paste(im, (32 - (x1 - x0) // 2 - x0, 56 - y1))
    return c

def hood_x(im):
    # 후드 가로 중심: 청색 천 중 맨 위 8행
    p = im.load()
    blue = [(x, y) for y in range(64) for x in range(64) if p[x, y][3] and p[x, y][2] > p[x, y][0] + 25]
    top = min(y for _, y in blue)
    xs = [x for x, y in blue if y < top + 8]
    return sum(xs) / len(xs)

def shift_x(im, dx):
    c = Image.new('RGBA', im.size, (0, 0, 0, 0)); c.paste(im, (dx, 0)); return c

# 11/23 사용자: 동·서 망치 머리 좌우를 바꿈(쐐기가 앞이 아니라 뒤로). 자루 축 기준 반전, 자루·몸은 그대로.
# (y0, y1, x0, x1, 2×자루축) — 후드 맞춤 이동이 끝난 64 캔버스 좌표. 이동량이 바뀌면 다시 잴 것.
HEAD_FLIP = {'east': (17, 23, 44, 56, 96), 'west': (11, 18, 17, 30, 49),
             # 같은 날 추가 요청: 남·북도 반전. 남쪽은 04 승인본 파일은 그대로 두고 이 4방향 세트에서만 반전
             'north': (9, 16, 43, 51, 92)}
# 11/23 사용자: 서쪽 자루 끝이 y47에서 떠 있음 -> y46의 자루 두 칸(x25,26)을 y48~55로 이어 바닥까지
WEST_HAFT = (46, 48, 56, (25, 26))

# 11/23 사용자: 남쪽은 반전 대신 넓은 석재 면이 정면을 보게 다시 그림(반전본은 쐐기가 후드에 1px 겹치고 머리가 돌아 보였음).
# 쐐기는 뒤를 향해 블록 위로 끝만 보임. 색은 원래 머리 색만 사용, 광원 오른쪽 위 -> 오른쪽 열 밝게.
SOUTH_HEAD = [  # x24~31(HX부터), y17~24. . 투명
    # 11/23 사용자: 동쪽 망치처럼 — 어두운 석재 바탕(B)에 구멍 점(H·J·I), 윗변 A + 오른쪽 위 밝은 점 C, 오른쪽 금속 띠 D
    '...AC...',
    'AAAAAAAC',
    'BBHBBJBD',
    'BIBBHBBD',
    'BBBJBBID',
    'BHBBBHBD',
    'BBJBBBBD',
    '.BBJJBB.',
]
SH_COL = {'A': '75665b', 'B': '5a433b', 'C': 'c3ae8c', 'D': '8e8179',
          'H': '442d2c', 'I': '7e5744', 'J': '342026'}   # 모두 동쪽 망치에 쓰인 색

def south_head(im):
    p = im.load()
    for y in range(18, 25):
        for x in range(18, 32): p[x, y] = (0, 0, 0, 0)   # 원래 머리 지움, 후드는 y21~23에서 x33부터
    for j, row in enumerate(SOUTH_HEAD):
        for i, ch in enumerate(row):
            if ch != '.':
                h = SH_COL[ch]; p[HX + i, 17 + j] = (int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), 255)
    straight_haft(p)
    return im

# 11/23 사용자: 남쪽 자루가 위 x25 -> 아래 x29로 기울어 있음 -> x27(어두운 면)·x28(밝은 면) 수직선으로 곧게.
# 손(피부색)은 자루 앞에 그대로 둠. 옛 자루 자리(x29 밝은 줄, 위쪽 x24~26)는 옆 몸 색이나 투명으로 메움. 머리도 x24~31로 옮겨 자루 위 가운데.
HX = 24
HAFT = (27, 28, 25, 56)            # 어두운 x, 밝은 x, 시작 y, 끝 y(제외)
OLD_HAFT = {(0x8e, 0x81, 0x79), (0x44, 0x2d, 0x2c), (0x34, 0x20, 0x26)}
SKIN = {(0xc4, 0x86, 0x6e), (0x96, 0x77, 0x5e), (0x7e, 0x57, 0x44)}
def straight_haft(p):
    # 동쪽 자루처럼 어두운 두 줄(342026·442d2c)에 가끔 밝은 점(5a433b·8e8179), 끝은 금속 마개
    dark, light = (0x34, 0x20, 0x26, 255), (0x44, 0x2d, 0x2c, 255)
    glint = {26: (0x8e, 0x81, 0x79, 255), 35: (0x5a, 0x43, 0x3b, 255), 41: (0x8e, 0x81, 0x79, 255), 47: (0x5a, 0x43, 0x3b, 255)}
    xd, xl, y0, y1 = HAFT
    for y in range(y0, 30):                       # 손 위: 옛 자루(x24~26) 지움
        for x in range(24, 27): p[x, y] = (0, 0, 0, 0)
    for y in range(34, y1):                       # 손 아래: 옛 자루 밝은 줄 x29를 오른쪽 몸 색으로
        if p[29, y][:3] in {(0x8e, 0x81, 0x79), (0x44, 0x2d, 0x2c)}:
            p[29, y] = p[30, y] if p[30, y][3] and p[30, y][:3] not in OLD_HAFT else (0, 0, 0, 0)
    for y in range(50, y1):                       # 발 위 옛 자루 끝(x29~30): 몸은 y50에서 끝나므로 투명
        for x in (29, 30):
            if p[x, y][:3] in OLD_HAFT: p[x, y] = (0, 0, 0, 0)
    for y in range(y0, y1):
        if p[xd, y][:3] not in SKIN: p[xd, y] = dark
        if p[xl, y][:3] not in SKIN: p[xl, y] = glint.get(y, light)
    p[xd, y1 - 1] = (0x5a, 0x43, 0x3b, 255); p[xl, y1 - 1] = (0x8e, 0x81, 0x79, 255)

def flip_head(im, y0, y1, x0, x1, ax2):
    src = im.copy(); s = src.load(); p = im.load()
    for y in range(y0, y1):
        for x in range(x0, x1): p[x, y] = (0, 0, 0, 0)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if s[x, y][3]: p[ax2 - x, y] = s[x, y]
    return im

# 11/23 사용자: 피벗은 몸 중심 기준 -> 방향을 바꿔도 후드가 남쪽 승인본 후드 위치에 오게 X만 정수 이동(Y는 bbox 하단 56 유지)
HOOD = hood_x(ref)
frames = {}
for d in DIRS:
    if d == 'south':
        im = south_head(ref.copy())
    else:
        im = place(delete_outline(to_pal(Image.open(RAW.format(d)).convert('RGBA'))))
        im = shift_x(im, round(HOOD - hood_x(im)))
        im = flip_head(im, *HEAD_FLIP[d])
        if d == 'west':
            p = im.load(); src_y, y0, y1, xs = WEST_HAFT
            for y in range(y0, y1):
                for x in xs: p[x, y] = p[x, src_y]
    im.save(OUT.format(d)); frames[d] = im

S = 6
for name, bgc in (('dark', (70, 70, 80)), ('light', (200, 200, 205))):
    sheet = Image.new('RGBA', (64 * S * 4, 64 * S), bgc + (255,))
    d_ = ImageDraw.Draw(sheet)
    for i, d in enumerate(DIRS):
        ox = i * 64 * S
        d_.rectangle([ox + 4*S, 4*S, ox + 60*S - 1, 60*S - 1], outline=(140, 140, 140))
        sheet.alpha_composite(frames[d].resize((64*S, 64*S), Image.NEAREST), (ox, 0))
        d_.line([(ox, 56*S), (ox + 64*S, 56*S)], fill=(80, 140, 255), width=2)
        d_.line([(ox + 32*S, 0), (ox + 32*S, 64*S)], fill=(80, 140, 255), width=2)
        d_.line([(ox, 0), (ox, 64*S)], fill=(0, 0, 0), width=1)
    sheet.save(f'02_final/compare_ENWS_guides_x{S}_{name}.png')
# 1배 비교 시트(무손실, 간격 0)
one = Image.new('RGBA', (256, 64), (0, 0, 0, 0))
for i, d in enumerate(DIRS): one.paste(frames[d], (i * 64, 0))
one.save('02_final/compare_ENWS_x1.png')
