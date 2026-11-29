# 11/24 사용자: 망치 머리를 약간 어두운 파란색 + 초승달 문양 (머리만, 자루는 나무 갈색 그대로, 기존 16색 팔레트 안에서)
# 머리 색(회갈색 돌)을 밝기 순서대로 망토 청색 4단계에 1:1로 바꾸되 한 단계 어둡게 치우침(가장 밝은 돌색도 3a4375까지만).
# 초승달 = 기존 밝은 회백색 c6b8ae, 앞면 왼쪽 위에 'C' 모양 6px. (나중에 물을 흡수하면 차오르는 표현은 이 머리 위에 따로)
from PIL import Image
C = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
BLUES = [C('291f31'), C('292749'), C('2e3463'), C('3a4375')]
MOON = C('c6b8ae')
HEAD_COLS = [C(h) for h in ('342026', '442d2c', '5a433b', '75665b', '7e5744', '8e8179', 'c3ae8c', 'a89079')]
lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
_order = sorted(HEAD_COLS, key=lum)
# 8색 → 4청색: 어두운 2색 → 291f31, 다음 2색 → 292749, 다음 2색 → 2e3463, 밝은 2색 → 3a4375
MAP = {c: BLUES[min(3, i // 2)] for i, c in enumerate(_order)}
# 11/24 사용자 변경: 머리는 어두운 회색(B안 = 마른 현실 회색 4색 38342e·3e3932·504a41·60594f, 흐르는 현실 그림은 16→20색), 망치 초승달은 없앰(너무 작아 안 보임 → 망토로)
GREYS = [C('38342e'), C('3e3932'), C('504a41'), C('60594f')]
MAP = {c: GREYS[min(3, i // 2)] for i, c in enumerate(_order)}
# 'C' 초승달: 8×8 머리 기준 상대 좌표(앞면 x1~6, y2~6 안)
CRESCENT = []   # 11/24 망치 문양 없음


def blue_head8(head):
    """승인 머리 8×8 크롭(넓은 면 정면, 쐐기 위)을 파란 머리 + 초승달로"""
    h = head.copy(); p = h.load()
    for y in range(h.height):
        for x in range(h.width):
            q = p[x, y]
            if q[3] and q[:3] in MAP: p[x, y] = MAP[q[:3]] + (255,)
    for x, y in CRESCENT: p[x, y] = MOON + (255,)
    return h


def blue_top_head(im, x0=16, x1=33):
    """프레임에서 세운 망치 머리(자루 위쪽 넓은 덩어리)를 찾아 같은 규칙으로 바꿈. 생성 장(f3·f11)·정지용.
    x0~x1 안에서 위에서부터 돌색 픽셀이 한 줄에 5개 이상인 줄을 머리로 보고, 3개 이하가 되면 멈춤(그 아래는 자루)"""
    p = im.load(); rows = []
    started = False
    for y in range(64):
        xs = [x for x in range(x0, x1) if p[x, y][3] and p[x, y][:3] in MAP]
        if len(xs) >= 5: rows.append((y, xs)); started = True
        elif started and len(xs) <= 3: break
        elif started: rows.append((y, xs))
    if not rows: return 0
    top = rows[0][0]; left = min(min(xs) for _, xs in rows if xs)
    n = 0
    for y, xs in rows:
        for x in xs: p[x, y] = MAP[p[x, y][:3]] + (255,); n += 1
    for dx, dy in CRESCENT:
        x, y = left + dx, top + dy
        pass
    return n
