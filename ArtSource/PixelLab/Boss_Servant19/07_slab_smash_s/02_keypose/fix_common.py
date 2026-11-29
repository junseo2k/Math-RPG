# 핵심 3장 공통 오류 일괄 수정 (2026-11-23 사용자 승인 후)
# 1) 망토 초승달: 승인 정지의 초승달(c6b8ae, x24~26 y42~47)을 망토 왼쪽 아래에 옮김. 망토 청색 픽셀 위에만 칠함
# 2) 망치 머리: f5·f12의 무늬 없는 머리를 승인 정지 머리(x24~31, y17~24)로 교체
# 3) 자루: f5·f12 밝은 자루를 승인 색(왼쪽 342026, 오른쪽 442d2c)으로
# 원본(candidates/)은 그대로, 결과는 03_fixed/
from PIL import Image
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('03_fixed', exist_ok=True)
idle = Image.open('../00_ref/south_neutral_approved.png').convert('RGBA')
ip = idle.load()
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
CAPE = {C(h) for h in ('291f31', '292749', '2e3463', '3a4375')}
MOON = C('c6b8ae')
MOON_PTS = [(x - 24, y - 42) for y in range(42, 48) for x in range(22, 28) if ip[x, y] == MOON]


def moon(im, x0, y0):
    p = im.load(); n = 0
    for dx, dy in MOON_PTS:
        if p[x0 + dx, y0 + dy] in CAPE:
            p[x0 + dx, y0 + dy] = MOON; n += 1
    return n


def clear(im, x0, y0, x1, y1):
    p = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p[x, y] = (0, 0, 0, 0)


# f5 (머리 위): 쐐기는 카메라 쪽이라 위 돌기 없이 승인 머리 6행(y18~23)을 x32~39, y4~9에
f5 = Image.open('candidates/key_f05_prep.png').convert('RGBA'); p = f5.load()
clear(f5, 32, 4, 39, 9)
f5.alpha_composite(idle.crop((24, 18, 32, 24)), (32, 4))
for y in range(10, 16):
    p[35, y] = C('342026'); p[36, y] = C('442d2c')
    if p[37, y][:3] in {C(h)[:3] for h in ('a89079', '7e5744')}:
        p[37, y] = (0, 0, 0, 0)
print('f5 moon', moon(f5, 29, 41))
f5.save('03_fixed/key_f05_prep.png')

# f8 (로컬 합성본): 초승달만. 몸통이 f5보다 3px 아래
f8 = Image.open('candidates/key_f08_hit.png').convert('RGBA')
print('f8 moon', moon(f8, 29, 44))
f8.save('03_fixed/key_f08_hit.png')

# f12 (복귀): 자루가 승인보다 x+1, 머리는 y+2 → 승인 머리(돌기 포함)를 x25~32, y19~26에
f12 = Image.open('candidates/key_f12_recover.png').convert('RGBA'); p = f12.load()
clear(f12, 24, 18, 31, 26)
f12.alpha_composite(idle.crop((24, 17, 32, 25)), (25, 19))
for y in range(27, 53):
    if p[28, y][3] and p[28, y][:3] == C('7e5744')[:3]:
        p[28, y] = C('342026')
    if p[29, y][3] and p[29, y][:3] == C('5a433b')[:3]:
        p[29, y] = C('442d2c')
# 망토 왼쪽(자루 뒤)이 없어 초승달 자리가 없음 → 승인 정지의 자루 왼쪽 망토(x20~26, y38~50)를 x+1로 뒤에 깔기
back = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
back.paste(idle.crop((20, 38, 27, 51)), (21, 38))
bp = back.load()
for y in range(38, 51):
    for x in range(21, 28):
        if bp[x, y][3] and bp[x, y][:3] not in {c[:3] for c in CAPE} | {MOON[:3]}:
            bp[x, y] = (0, 0, 0, 0)          # 손·자루 등 망토 아닌 픽셀은 버림
back.alpha_composite(f12)
back.save('03_fixed/key_f12_recover.png')
print('done')
