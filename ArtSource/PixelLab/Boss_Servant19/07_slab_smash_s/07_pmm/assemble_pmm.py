# pixminimax 구간 A·B·C + 옷 통일 핵심 자세로 13장 조립 (2026-11-23). 생성본의 흩어진 점(먼지·파편, 4px 이하 덩어리)은 제거 — 효과는 별도 제작
from PIL import Image, ImageDraw
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('frames', exist_ok=True)
U = '../06_unified/frames/f%02d.png'
# v3(11/23 팔·다리 수정 핵심 자세로 3구간 재생성). 구간 B가 버티기 직후 바로 접촉 → 접촉이 f7로 1장 당겨짐
SEQ = [('idle', U % 1), ('lift', 'v3/segA/g1.png'), ('lift', 'v3/segA/g2.png'), ('lift', 'v3/segA/g3.png'), ('hold*', U % 5),
       ('hold', 'v3/segB/g1.png'), ('CONTACT', 'v3/segB/g2.png'), ('impact', 'v3/segB/g3.png'), ('low*', U % 8),
       ('lift', 'v3/segC8/g3.png'), ('swing', 'v3/segC8/g6.png'), ('recover*', U % 12), ('idle', U % 13)]


def despeckle(im):
    p = im.load(); seen = set(); removed = 0
    for y in range(64):
        for x in range(64):
            if p[x, y][3] and (x, y) not in seen:
                comp = [(x, y)]; seen.add((x, y)); i = 0
                while i < len(comp):
                    cx, cy = comp[i]; i += 1
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            q = (cx + dx, cy + dy)
                            if 0 <= q[0] < 64 and 0 <= q[1] < 64 and q not in seen and p[q][3]:
                                seen.add(q); comp.append(q)
                if len(comp) <= 4:
                    for q in comp: p[q] = (0, 0, 0, 0)
                    removed += len(comp)
    return removed


fr = []
for i, (lab, src) in enumerate(SEQ):
    im = Image.open(src).convert('RGBA'); n = despeckle(im); fr.append(im)
    im.save('frames/f%02d.png' % (i + 1)); print('f%-2d %-9s %-22s removed %d bbox %s' % (i + 1, lab, src, n, im.getbbox()))
sheet = Image.new('RGBA', (64 * 13, 64), (0, 0, 0, 0))
for i, f in enumerate(fr): sheet.paste(f, (64 * i, 0))
sheet.save('slab_smash_s_pmm_sheet.png')
gs = []
for i, f in enumerate(fr):
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(f)
    b = bg.resize((256, 256), Image.NEAREST); d = ImageDraw.Draw(b)
    d.rectangle([16, 16, 239, 239], outline=(110, 110, 110)); d.line([(0, 224), (256, 224)], fill=(60, 140, 255)); d.line([(128, 0), (128, 256)], fill=(60, 140, 255))
    d.text((4, 3), 'f%d %s' % (i + 1, SEQ[i][0]), fill=(255, 255, 0) if 'CONTACT' in SEQ[i][0] else (230, 230, 230)); gs.append(b)
gs[0].save('slab_smash_s_pmm_12fps_x4.gif', save_all=True, append_images=gs[1:], duration=[83] * 12 + [583], loop=0, disposal=2)
row = Image.new('RGBA', (256 * 7, 512), (30, 30, 36, 255))
for i, g in enumerate(gs): row.paste(g, ((i % 7) * 256, (i // 7) * 256))
row.save('slab_smash_s_pmm_frames_x4.png')
ref = {q[:3] for q in Image.open(U % 1).convert('RGBA').get_flattened_data() if q[3]}
allc = set(); al = set()
for f in fr: allc |= {q[:3] for q in f.get_flattened_data() if q[3]}; al |= set(f.getchannel('A').get_flattened_data())
print('sheet', sheet.size, 'colors', len(allc), 'outside', len(allc - ref), 'alpha', sorted(al))
for i, f in enumerate(fr):
    x0, y0, x1, y1 = f.getbbox(); print('f%d margin L%d R%d T%d B%d' % (i + 1, x0, 64 - x1, y0, 64 - y1), end=' | ')
