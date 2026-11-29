# 공용 모션 v2(자루 끝 찍기) 남쪽 10장 조립 (2026-11-24). 키·유지 = 로컬(02_keypose), f3·f9 = pixminimax, 처음·끝 = 승인 정지.
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
src = open('../07_slab_smash_s/10_cape_curve/cape_curve.py', encoding='utf-8').read(); src = src[:src.index('PLAN =')]
d0 = os.getcwd(); os.chdir('../07_slab_smash_s/10_cape_curve'); ns = {'__file__': os.path.abspath('cape_curve.py')}; exec(src, ns); os.chdir(d0)
IDLE = '../05_hammer_idle_4dir/02_final/boss_servant19_hammer_idle_south.png'
# 11/24 15장(1.25초): 준비 = 천천히 들기 4장 + 최고점 버팀 2장(패턴 전조), 접촉 f8, 마침 = 유지 후 천천히 일어나기·보조 손 돌아오기 4장
SEQ = [('idle', IDLE), ('RELEASE', '02_keypose/key_f02.png'), ('lift', '03_pmm/seg1/g1.png'), ('lift', '02_keypose/key_lift2.png'),
       ('lift', '02_keypose/key_lift3.png'), ('PEAK', '02_keypose/key_f04.png'), ('PEAK hold', '02_keypose/key_peak_hold.png'),
       ('CONTACT', '02_keypose/key_f05.png'), ('settle', '02_keypose/key_f06.png'), ('hold', '02_keypose/key_f07.png'),
       ('hold', '02_keypose/key_f08.png'), ('rise', '02_keypose/key_rise.png'), ('aux back', '02_keypose/key_aux_back.png'),
       ('REGRIP', '03_pmm/seg2/g1.png'), ('idle', IDLE)]
os.makedirs('04_candidate/frames', exist_ok=True); fr = []
for i, (lab, p) in enumerate(SEQ):
    im = Image.open(p).convert('RGBA')
    if '03_pmm' in p: ns['despeckle'](im, 6)
    im.save('04_candidate/frames/f%02d.png' % (i + 1)); fr.append(im)
sheet = Image.new('RGBA', (64 * len(fr), 64), (0, 0, 0, 0))
for i, f in enumerate(fr): sheet.paste(f, (64 * i, 0))
sheet.save('04_candidate/boss_servant19_shared_butt_tap_s.png')
gs = []
for i, f in enumerate(fr):
    n = i + 1; bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(f)
    b = bg.resize((256, 256), Image.NEAREST); d = ImageDraw.Draw(b)
    d.rectangle([16, 16, 239, 239], outline=(110, 110, 110)); d.line([(0, 224), (256, 224)], fill=(60, 140, 255)); d.line([(128, 0), (128, 256)], fill=(60, 140, 255))
    d.ellipse([28 * 4 - 5, 55 * 4 - 5, 28 * 4 + 8, 55 * 4 + 8], outline=(255, 40, 40) if n >= 8 else (120, 60, 60), width=2)
    d.text((4, 3), 'f%d %s' % (n, SEQ[i][0]), fill=(255, 255, 0) if SEQ[i][0].isupper() else (230, 230, 230)); gs.append(b)
gs[0].save('04_candidate/boss_servant19_shared_butt_tap_s_12fps_x4.gif', save_all=True, append_images=gs[1:], duration=[83] * (len(fr) - 1) + [583], loop=0, disposal=2)
row = Image.new('RGBA', (256 * 5, 768), (30, 30, 36, 255))
for i, g in enumerate(gs): row.paste(g, ((i % 5) * 256, (i // 5) * 256))
row.save('04_candidate/frames_x4.png')
ref = {q[:3] for q in fr[0].get_flattened_data() if q[3]}; allc = set(); al = set()
for f in fr: allc |= {q[:3] for q in f.get_flattened_data() if q[3]}; al |= set(f.getchannel('A').get_flattened_data())
print('sheet', sheet.size, 'colors', len(allc), 'outside', len(allc - ref), 'alpha', sorted(al))
for i, f in enumerate(fr):
    x0, y0, x1, y1 = f.getbbox(); p = f.load(); butt = max(y for y in range(64) for x in (27, 28) if p[x, y][3])
    print('f%d L%d T%d B%d butt y%d' % (i + 1, x0, y0, 64 - y1, butt), end=' | ')
