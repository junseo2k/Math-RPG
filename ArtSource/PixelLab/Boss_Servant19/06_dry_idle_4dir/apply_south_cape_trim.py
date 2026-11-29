# 11/24 사용자 "정지도 같이 바꿈": 석판 파쇄 v2 남쪽 망토(좁은 왼쪽·초승달 없음·흔적 정리)를 정지 그림에 반영.
# 흐르는 현실 = 석판 파쇄 v2 f13 (승인 정지와 망토 픽셀만 다름, 몸·망치 동일 확인).
# 마른 현실 = 기존 마른 남쪽에서 바뀐 망토 픽셀만 같은 1:1 색 치환으로 바꿈(해진 끝단 등 나머지는 그대로). 원본은 각 폴더 history에 보관.
import os
from collections import Counter
from PIL import Image
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FO = os.path.join(B, '05_hammer_idle_4dir/01_raw/south_before_cape_trim/boss_servant19_hammer_idle_south.png')
DO = os.path.join(B, '06_dry_idle_4dir/01_history/south_before_cape_trim/boss_servant19_hammer_idle_dry_south.png')
FN = os.path.join(B, '07_slab_smash_s/10_cape_curve/frames/f13.png')
fo, do, fn = (Image.open(p).convert('RGBA') for p in (FO, DO, FN))
a, b, c = fo.load(), do.load(), fn.load()
# 흐르는→마른 색 대응을 기존 두 승인본에서 읽음(같은 자리 픽셀 다수결)
pairs = {}
for y in range(64):
    for x in range(64):
        if a[x, y][3] and b[x, y][3]: pairs.setdefault(a[x, y][:3], Counter())[b[x, y][:3]] += 1
MAP = {k: v.most_common(1)[0][0] for k, v in pairs.items()}
dn = do.copy(); d = dn.load(); n = 0
for y in range(64):
    for x in range(64):
        if a[x, y] == c[x, y]: continue
        n += 1
        if c[x, y][3] == 0: d[x, y] = (0, 0, 0, 0)
        elif a[x, y][3] and b[x, y][3] == 0: pass          # 마른 현실에서 해져 뚫린 자리는 그대로 둠
        else: d[x, y] = MAP[c[x, y][:3]] + (255,)
fn.save(os.path.join(B, '05_hammer_idle_4dir/02_final/boss_servant19_hammer_idle_south.png'))
dn.save(os.path.join(B, '06_dry_idle_4dir/02_final/boss_servant19_hammer_idle_dry_south.png'))
ref = {q[:3] for q in do.get_flattened_data() if q[3]} | {q[:3] for q in fo.get_flattened_data() if q[3]}
for nm, im in (('flow', fn), ('dry', dn)):
    cs = {q[:3] for q in im.get_flattened_data() if q[3]}
    print(nm, im.size, im.getbbox(), 'colors', len(cs), 'outside', len(cs - ref), 'alpha', sorted(set(im.getchannel('A').get_flattened_data())))
print('changed px', n)
