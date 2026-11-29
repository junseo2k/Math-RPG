# 승인 남쪽 정지에서 망치(머리·자루)와 팔·손을 뺀 "옷 기준 몸" 만들기 (2026-11-23 사용자: 승인 정지 옷으로 통일)
# 지울 영역은 좌표 상자로 정함(색만으로 부위를 고르지 않음). 빈 칸은 같은 행 양옆 몸 픽셀로 채우고, 한쪽이 바깥이면 투명.
from PIL import Image
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
idle = Image.open('../00_ref/south_neutral_approved.png').convert('RGBA'); ip = idle.load()
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
ARMC = {C(h) for h in ('c4866e', '96775e', '7e5744')}
rm = set()
rm |= {(x, y) for x in range(24, 32) for y in range(17, 25)}          # 망치 머리
rm |= {(x, y) for x in (27, 28) for y in range(25, 56)}               # 자루
rm |= {(x, y) for x in range(26, 31) for y in range(30, 34)}          # 위 손
rm |= {(x, y) for x in range(28, 37) for y in range(35, 39) if ip[x, y] in ARMC}  # 몸을 가로지르는 아래 팔
rm |= {(29, 38), (30, 38), (29, 45), (29, 46)}                                 # 자루 옆 매듭
body = idle.copy(); bp = body.load()
for x, y in rm: bp[x, y] = (0, 0, 0, 0)


def near(x, y, step):
    for k in range(1, 5):
        q = (x + step * k, y)
        if 0 <= q[0] < 64 and q not in rm and ip[q][3]:
            return k, ip[q]
    return None


for x, y in sorted(rm):
    l, r = near(x, y, -1), near(x, y, 1)
    if l and r:
        if l[1] == C('c6b8ae'):          # 초승달을 자루 자리로 늘리지 않음
            bp[x, y] = r[1]
        else:
            bp[x, y] = l[1] if l[0] <= r[0] else r[1]
# 2차: 가로로 못 채운 몸 안 구멍은 위아래 몸 픽셀로
def vnear(x, y, step):
    for k in range(1, 4):
        q = (x, y + step * k)
        if bp[q][3]:
            return k, bp[q]
    return None


for x, y in sorted(rm):
    if bp[x, y][3] == 0:
        u, d = vnear(x, y, -1), vnear(x, y, 1)
        if u and d and x >= 29:
            bp[x, y] = u[1] if u[0] <= d[0] else d[1]
# 3차(11/23 사용자 '망토 뒤에 손잡이가 남았나?'): 팔·자루를 지운 망토 쪽(x<=30, y36~38)은 가로로 채우면
# 어두운 띠·갈색 조각이 남아 자루처럼 보임 → 바로 아래 망토 픽셀로 채움
for y in (38, 37, 36):
    for x in range(22, 31):
        if (x, y) in rm and bp[x, y + 1][3]:
            bp[x, y] = bp[x, y + 1]
body.save('idle_body_clean.png')
mask = Image.new('L', (64, 64), 0); mp = mask.load()
for x, y in rm: mp[x, y] = 255
mask.save('idle_body_clean_removed_mask.png')
print('removed', len(rm), 'bbox', body.getbbox())
