# 11/23 사용자 Aseprite 편집본(03_user_edit/compare_ENWS_x1.aseprite) 기준. 북쪽은 편집본 그대로(북쪽 자루 수정은 사용자가 되돌리라 함).
# 남쪽 자루(x27 어두움·x28 밝음, 이미 곧음)에 동쪽 자루처럼 밝은 감김 띠·녹 점을 더한다. 손(y29~34, 사용자 편집 포함)은 그대로.
# make4.py를 다시 돌리면 사용자 편집이 사라짐 -> 이후 수정은 이 스크립트처럼 편집본에서 출발.
from PIL import Image

SRC = '03_user_edit/frames/frame_{:02d}.png'      # ase_read.py로 꺼낸 프레임 1~4 = E N W S
OUT = '02_final/boss_servant19_hammer_idle_{}.png'
DIRS = ['east', 'north', 'west', 'south']

def rgb(h): return (int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), 255)
XD, XL = 27, 28
PAINT = {  # y: (x27 색, x28 색)  — 동쪽 자루의 감김 띠(96775e·a89079)와 녹 점(7e5744)
    38: (rgb('96775e'), rgb('a89079')),
    45: (rgb('96775e'), rgb('a89079')),
    46: (None, rgb('7e5744')),
    52: (None, rgb('7e5744')),
}

def fix_south(im):
    p = im.load()
    for y, (cd, cl) in PAINT.items():
        if cd: p[XD, y] = cd
        if cl: p[XL, y] = cl
    return im

frames = [Image.open(SRC.format(i + 1)).convert('RGBA') for i in range(4)]
frames[3] = fix_south(frames[3])

# 11/23 사용자: 북·서 망치가 너무 높음 -> 동·남처럼 머리 높이 근처로. 손이 머리 바로 아래(북 y22, 서 y22)라
# 손은 그대로 두고 머리와 손 사이 자루(4행)만 줄여 머리를 4px 내림. 더 내리려면 손·팔도 옮겨야 함.
SKIN = {(0xc4, 0x86, 0x6e), (0x96, 0x77, 0x5e), (0x7e, 0x57, 0x44)}
DROP = {  # 방향: (머리 y0, 머리 y1(제외), 지울 y1(제외), x0, x1, 내릴 칸)
    'north': (9, 18, 22, 40, 51, 4),
    'west': (11, 18, 22, 15, 33, 4),   # x31~32 쐐기 끝 포함, 후드 그늘은 x33부터
}
def is_hammer(c): return c[3] and not (c[2] > c[0] + 25) and c[:3] not in SKIN

def drop_head(im, y0, y1, yc, x0, x1, dy):
    p = im.load()
    head = {(x, y): p[x, y] for y in range(y0, y1) for x in range(x0, x1) if is_hammer(p[x, y])}
    for y in range(y0, yc):
        for x in range(x0, x1):
            if is_hammer(p[x, y]): p[x, y] = (0, 0, 0, 0)
    for (x, y), c in head.items(): p[x, y + dy] = c
    return im

for i, d in enumerate(DIRS):
    if d in DROP: frames[i] = drop_head(frames[i], *DROP[d])

# 11/23 사용자: 북쪽은 손까지 내려 후드 높이에 맞춤 -> 머리·손·그 사이 자루를 5px 더 내림(망토 위에 얹힘)
def drop_group(im, y0, y1, x0, x1, dy, dx=0):
    p = im.load()
    grp = {(x, y): p[x, y] for y in range(y0, y1) for x in range(x0, x1)
           if p[x, y][3] and not (p[x, y][2] > p[x, y][0] + 25)}
    for (x, y) in grp: p[x, y] = (0, 0, 0, 0)
    for (x, y), c in grp.items(): p[x + dx, y + dy] = c
    return im
NORTH_GROUP = (13, 29, 42, 51, 5, 2)   # dx 2: 머리가 망토 어깨(x42~44)를 덮지 않게 오른쪽으로   # 1차 내림 뒤 좌표: 머리 y13~, 손 y22~27, 자루 ~y28. x41 이하는 망토 그늘이라 제외
frames[DIRS.index('north')] = drop_group(frames[DIRS.index('north')], *NORTH_GROUP)

# 11/23 사용자: 서쪽은 손이 자루 맨 위(머리 바로 밑)를 잡음 -> 동·남처럼 머리 아래 5행쯤에서 잡도록 두 팔을 5px 내림.
# 팔 픽셀은 색으로 가리면 자루·옷과 섞여서 좌표로 직접 지정(위 과정을 거친 64 캔버스 기준). 비운 자리: 자루 열(x25·26)은 자루 색, 나머지는 투명.
WEST_ARM = {22: (24, 27), 23: (24, 25, 26, 27), 24: (24, 25, 26, 27, 28), 25: (27, 28, 29), 26: (27, 28, 29, 30),
            27: (29, 30, 31), 28: (30, 31), 29: (27,), 30: (24, 25, 26, 27), 31: (24, 25, 26, 27, 28, 29, 30, 31),
            32: (26, 28, 29, 30), 33: (29, 30)}
ARM_DY = 5
HAFT_FILL = {25: (0x5a, 0x43, 0x3b, 255), 26: (0x34, 0x20, 0x26, 255)}
def move_west_arms(im):
    p = im.load()
    arm = {(x, y): p[x, y] for y, xs in WEST_ARM.items() for x in xs}
    for (x, y) in arm: p[x, y] = HAFT_FILL.get(x, (0, 0, 0, 0))
    for (x, y), c in arm.items(): p[x, y + ARM_DY] = c
    p[32, 36] = (0x7e, 0x57, 0x44, 255)   # 내린 아래팔과 몸통 사이 1px 틈 메움
    return im
frames[DIRS.index('west')] = move_west_arms(frames[DIRS.index('west')])
for d, im in zip(DIRS, frames):
    im.save(OUT.format(d))
one = Image.new('RGBA', (256, 64), (0, 0, 0, 0))
for i, im in enumerate(frames): one.paste(im, (i * 64, 0))
one.save('02_final/compare_ENWS_x1.png')
S = 6
big = Image.new('RGBA', (256 * S, 64 * S), (70, 70, 80, 255))
big.alpha_composite(one.resize((256 * S, 64 * S), Image.NEAREST))
big.save('02_final/compare_ENWS_x6_dark.png')
