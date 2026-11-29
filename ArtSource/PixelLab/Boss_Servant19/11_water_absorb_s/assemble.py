# 물 흡수 남쪽 13장 조립 (2026-11-24). f1·f13 = 승인 정지, f2~f4 로컬, f5~f9 로컬 키·유지, f10~f12 = pixminimax 구간 C g4·g5·g6(6px 이하 점 제거)
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
src = open('../07_slab_smash_s/10_cape_curve/cape_curve.py', encoding='utf-8').read(); src = src[:src.index('PLAN =')]
d0 = os.getcwd(); os.chdir('../07_slab_smash_s/10_cape_curve'); ns = {'__file__': os.path.abspath('cape_curve.py')}; exec(src, ns); os.chdir(d0)
IDLE = '../05_hammer_idle_4dir/02_final/boss_servant19_hammer_idle_south.png'
SEQ = [('idle', IDLE), ('turn', '02_keypose/turn_f02.png'), ('turn', '02_keypose/turn_f03.png'), ('lower', '02_keypose/turn_f04.png'),
       ('CONTACT', '02_keypose/key_f05.png'), ('press', '02_keypose/key_f06.png'), ('press', '02_keypose/key_f07.png'),
       ('hold JUDGE', '02_keypose/key_f08.png'), ('hold', '02_keypose/key_f09.png'), ('release', '03_pmm/segC/g4.png'),
       ('turn back', '03_pmm/segC/g5.png'), ('recover', '03_pmm/segC/g6.png'), ('idle', IDLE)]
os.makedirs('04_final/frames', exist_ok=True)
fr = []
for i, (lab, p) in enumerate(SEQ):
    im = Image.open(p).convert('RGBA')
    if 'segC' in p: ns['despeckle'](im, 6)
    im.save('04_final/frames/f%02d.png' % (i + 1)); fr.append(im)
sheet = Image.new('RGBA', (64 * 13, 64), (0, 0, 0, 0))
for i, f in enumerate(fr): sheet.paste(f, (64 * i, 0))
sheet.save('04_final/boss_servant19_water_absorb_s.png')
S = 4; gs = []
for i, f in enumerate(fr):
    n = i + 1; bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(f)
    b = bg.resize((256, 256), Image.NEAREST); d = ImageDraw.Draw(b)
    d.rectangle([16, 16, 239, 239], outline=(110, 110, 110)); d.line([(0, 224), (256, 224)], fill=(60, 140, 255)); d.line([(128, 0), (128, 256)], fill=(60, 140, 255))
    d.text((4, 3), 'f%d %s' % (n, SEQ[i][0]), fill=(255, 255, 0) if n == 5 else (255, 120, 60) if n == 8 else (230, 230, 230)); gs.append(b)
gs[0].save('04_final/boss_servant19_water_absorb_s_12fps_x4.gif', save_all=True, append_images=gs[1:], duration=[83] * 12 + [583], loop=0, disposal=2)
row = Image.new('RGBA', (256 * 7, 512), (30, 30, 36, 255))
for i, g in enumerate(gs): row.paste(g, ((i % 7) * 256, (i // 7) * 256))
row.save('04_final/frames_x4.png')
ks = Image.new('RGBA', (256 * 4, 256), (30, 30, 36, 255))
for j, i in enumerate((0, 4, 6, 7)): ks.paste(gs[i], (j * 256, 0))
ks.save('04_final/keyposes_x4.png')
ref = {q[:3] for q in fr[0].get_flattened_data() if q[3]}; allc = set(); al = set()
for f in fr: allc |= {q[:3] for q in f.get_flattened_data() if q[3]}; al |= set(f.getchannel('A').get_flattened_data())
print('sheet', sheet.size, 'colors', len(allc), 'outside', len(allc - ref), 'alpha', sorted(al))
for i, f in enumerate(fr):
    x0, y0, x1, y1 = f.getbbox(); p = f.load()
    feet = [x for x in range(64) if p[x, 55][3]]
    print('f%d L%d R%d T%d B%d feet55 %s' % (i + 1, x0, 64 - x1, y0, 64 - y1, (min(feet), max(feet)) if feet else '-'), end=' | ')
