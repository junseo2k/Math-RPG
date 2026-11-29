# 마른 현실: 흐르는 현실 확정본(00_ref, 05 _v4)의 후드·망토 청색 4색을 채도 낮은 회갈색으로 1:1 치환 + 망토 아래 끝 작은 해짐.
# 그 밖의 픽셀(후드 안 161218, 초승달, 몸, 망치, 손)은 그대로. 확대·축소·이동 없음 -> 피벗·발 위치 원본과 같음.
# 사용: python make_dry.py south   (남쪽 시험)  /  python make_dry.py   (4방향 + 비교 시트)
import colorsys, sys
from PIL import Image

DIRS = ['east', 'north', 'west', 'south']
SRC = '00_ref/boss_servant19_hammer_idle_{}.png'
OUT = '02_final/boss_servant19_hammer_idle_dry_{}.png'
HUE, SAT = 35 / 360, 0.10    # 회갈색: 색상 35°, 채도 0.10 (원본 청색은 0.23~0.37)

def grey_brown(c):
    _, l, _ = colorsys.rgb_to_hls(*[v / 255 for v in c])   # 명도는 원본 그대로 -> 명암 덩어리 유지
    return tuple(round(v * 255) for v in colorsys.hls_to_rgb(HUE, l, SAT))

CLOTH = [(0x29, 0x1f, 0x31), (0x29, 0x27, 0x49), (0x2e, 0x34, 0x63), (0x3a, 0x43, 0x75)]
MAP = {c: grey_brown(c) for c in CLOTH}
# 11/23 사용자: 망토 뒷면 그림자(가장 어두운 291f31 -> 2c2924, 명도 0.16)가 어색함 -> 명도 0.20으로 조금 밝게(다음 단계 0.22와는 구분)
MAP[CLOTH[0]] = tuple(round(v * 255) for v in colorsys.hls_to_rgb(HUE, 0.20, SAT))

# 11/23 사용자: "진짜 거지꼴처럼" 뜯기고 낡은 흔적 더 -> 해짐 대신 wear(): 들쭉날쭉 끝단, 옆 찢김, 구멍, 덧댄 천, 바램·때.
# 색은 기존 16색 안에서만(덧댄 천 75665b, 바늘땀 a89079 = 망치·자루 색). 방향마다 고정 시드라 다시 만들어도 같음.
import random
SEED = {'east': 11, 'north': 23, 'west': 37, 'south': 41}
RAMP = CLOTH                     # 어두운 -> 밝은 순(291f31, 292749, 2e3463, 3a4375)
PATCH, STITCH = (0x75, 0x66, 0x5b), (0xa8, 0x90, 0x79)
# 11/23 v3(더 낡게: LOW 0.35, 끝단 1~6, 옆 5, 구멍 6, 비스듬한 찢김 2, 덧댐 2, 바램 0.18·때 0.10)는 반려 —
# 몸통 쪽 구멍이 많아 몸이 투명해 보임. 사용자 지시로 v2 값으로 되돌림(같은 시드라 v2와 같은 결과).
LOW, HEM = 0.45, [0, 1, 1, 2, 2, 3, 4]
FADE, GRIME = 0.12, 0.06

def pieces(p):
    seen, n = set(), 0
    for y in range(64):
        for x in range(64):
            if p[x, y][3] and (x, y) not in seen:
                n += 1; st = [(x, y)]; seen.add((x, y))
                while st:
                    a, b = st.pop()
                    for i in (-1, 0, 1):
                        for j in (-1, 0, 1):
                            q = (a + i, b + j)
                            if 0 <= q[0] < 64 and 0 <= q[1] < 64 and q not in seen and p[q][3]:
                                seen.add(q); st.append(q)
    return n

def wear(im, d):
    rng = random.Random(SEED[d]); p = im.load()
    is_cloth = lambda x, y: 0 <= x < 64 and 0 <= y < 64 and p[x, y][3] and p[x, y][:3] in CLOTH
    cloth = [(x, y) for y in range(64) for x in range(64) if is_cloth(x, y)]
    ytop, ymax = min(y for _, y in cloth), max(y for _, y in cloth)
    low = lambda y: y >= ytop + (ymax - ytop) * LOW          # 낡음은 망토 아래쪽에만(후드·어깨는 그대로)
    base = pieces(p); cuts = []
    def cut(x, y):
        if not is_cloth(x, y): return
        keep = p[x, y]; p[x, y] = (0, 0, 0, 0)
        if pieces(p) > base: p[x, y] = keep
        else: cuts.append((x, y))
    # 1) 들쭉날쭉 끝단: 끝단 열마다 0~4px
    for x in sorted({x for x, _ in cloth}):
        yb = max(y for cx, y in cloth if cx == x)
        if yb < ymax - 5 or (yb + 1 < 64 and p[x, yb + 1][3]): continue
        for k in range(rng.choice(HEM)): cut(x, yb - k)
    # 2) 옆 찢김: 옆 가장자리 3곳을 1~2px 안쪽으로
    side = [(x, y) for x, y in cloth if low(y) and (not p[x - 1, y][3] or not p[x + 1, y][3])]
    for x, y in rng.sample(side, min(3, len(side))):
        dx = 1 if not p[x - 1, y][3] else -1
        for k in range(rng.choice([1, 2])): cut(x + dx * k, y)
    # 11/23 사용자: 낡은 흔적은 망토 끝(끝단·옆 가장자리)에만, 안쪽은 색으로 채움 -> 구멍·덧댄 천·바램/때는 넣지 않음.
    # (이전 단계: 구멍 3곳, 덧댄 천 3×2, 바램 12%·때 6% — 01_history/v4_wear_v2_with_holes)
    return len(cuts)

def make(d):
    im = Image.open(SRC.format(d)).convert('RGBA')
    n = wear(im, d)
    p = im.load()
    for y in range(64):
        for x in range(64):
            if p[x, y][3] and p[x, y][:3] in MAP: p[x, y] = MAP[p[x, y][:3]] + (255,)
    im.save(OUT.format(d))
    return im, n

if __name__ == '__main__':
    dirs = sys.argv[1:] or DIRS
    pairs = []
    for d in dirs:
        dry, n = make(d); print(d, 'cut px', n)
        pairs.append((Image.open(SRC.format(d)).convert('RGBA'), dry))
    # 검수 비교 시트: 방향마다 [흐르는 | 마른] 1배, 간격 0
    sheet = Image.new('RGBA', (128 * len(pairs), 64), (0, 0, 0, 0))
    for i, (a, b) in enumerate(pairs):
        sheet.paste(a, (i * 128, 0)); sheet.paste(b, (i * 128 + 64, 0))
    tag = '_'.join(dirs) if sys.argv[1:] else 'ENWS'
    sheet.save(f'02_final/compare_flow_vs_dry_{tag}_x1.png')
    S = 6
    for name, bg in (('dark', (70, 70, 80)), ('light', (200, 200, 205))):
        big = Image.new('RGBA', (sheet.width * S, 64 * S), bg + (255,))
        big.alpha_composite(sheet.resize((sheet.width * S, 64 * S), Image.NEAREST))
        big.save(f'02_final/compare_flow_vs_dry_{tag}_x{S}_{name}.png')
