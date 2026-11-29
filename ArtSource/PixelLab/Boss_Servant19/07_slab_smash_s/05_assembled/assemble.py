# 13장 조립(1배 시트 832x64, 간격·패딩 0) + 12fps 보조선 GIF + 검사. 2026-11-23
from PIL import Image, ImageDraw
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = '../'
SRC = [('idle', R + '00_ref/south_neutral_approved.png'),
       ('lift', R + '04_inbetween/fixed/f02.png'), ('lift', R + '04_inbetween/fixed/f03.png'),
       ('lift', R + '04_inbetween/fixed/f04.png'), ('hold*', R + '02_keypose/03_fixed/key_f05_prep.png'),
       ('hold', R + '04_inbetween/local/f06.png'), ('smash', R + '04_inbetween/local/f07.png'),
       ('CONTACT*', R + '02_keypose/03_fixed/key_f08_hit.png'), ('low', R + '04_inbetween/local/f09.png'),
       ('recover', R + '04_inbetween/local/f10.png'), ('turn', R + '04_inbetween/fixed/f11.png'),
       ('recover*', R + '02_keypose/03_fixed/key_f12_recover.png'), ('idle', R + '00_ref/south_neutral_approved.png')]
fr = [Image.open(p).convert('RGBA') for _, p in SRC]
sheet = Image.new('RGBA', (64 * len(fr), 64), (0, 0, 0, 0))
for i, f in enumerate(fr): sheet.paste(f, (64 * i, 0))
sheet.save('slab_smash_s_candidate_sheet.png')
S = 4; gs = []
for i, f in enumerate(fr):
    bg = Image.new('RGBA', (64, 64), (46, 48, 58, 255)); bg.alpha_composite(f)
    b = bg.resize((64 * S, 64 * S), Image.NEAREST); d = ImageDraw.Draw(b)
    d.rectangle([4 * S, 4 * S, 60 * S - 1, 60 * S - 1], outline=(110, 110, 110))
    d.line([(0, 56 * S), (64 * S, 56 * S)], fill=(60, 140, 255)); d.line([(32 * S, 0), (32 * S, 64 * S)], fill=(60, 140, 255))
    col = (255, 40, 40) if i + 1 >= 8 else (140, 60, 60)
    d.ellipse([36 * S - 5, 58 * S - 5, 36 * S + 5, 58 * S + 5], outline=col, width=2)
    d.text((4, 3), 'f%d %s' % (i + 1, SRC[i][0]), fill=(255, 255, 0) if i == 7 else (230, 230, 230))
    gs.append(b)
gs[0].save('slab_smash_s_candidate_12fps_x4.gif', save_all=True, append_images=gs[1:],
           duration=[83] * 12 + [583], loop=0, disposal=2)
row = Image.new('RGBA', (64 * S * 7, 64 * S * 2), (30, 30, 36, 255))
for i, g in enumerate(gs): row.paste(g, ((i % 7) * 64 * S, (i // 7) * 64 * S))
row.save('slab_smash_s_candidate_frames_x4.png')
# 검사
ref = {q[:3] for q in fr[0].get_flattened_data() if q[3]}
allc = set(); alphas = set()
for i, f in enumerate(fr):
    allc |= {q[:3] for q in f.get_flattened_data() if q[3]}; alphas |= set(f.getchannel('A').get_flattened_data())
    x0, y0, x1, y1 = f.getbbox()
    print('f%-2d bbox x%d-%d y%d-%d  margin L%d R%d T%d B%d' % (i + 1, x0, x1 - 1, y0, y1 - 1, x0, 63 - (x1 - 1), y0, 63 - (y1 - 1)))
print('sheet', sheet.size, 'frames', len(fr), 'colors', len(allc), 'outside palette', len(allc - ref), 'alpha', sorted(alphas))
