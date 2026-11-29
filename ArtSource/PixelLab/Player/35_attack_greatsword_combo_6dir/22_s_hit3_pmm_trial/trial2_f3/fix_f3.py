"""11/25 trial2 3번(gen2) 한 장 수정. gen2 본체는 흰 효과 아래 손·검·팔이 없어서(250px 가림) 키 포즈 부품으로 다시 그린다.
3번 = 손이 이마 앞(51,58)까지 내려온 순간, 검은 위로 서 있지만 카메라 쪽으로 기울어 짧음(90°, 14px).
흰 검격은 별도 레이어: gen2에서 떼어 낸 흰 픽셀 → 팔레트 가장 밝은 색 fde6bd로 바꿔 둠(흰색은 16색 밖)."""
import os,sys
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..'))
import keypose_arms_v2 as K          # import 시 작업 폴더가 21_s_hit3_aseprite로 바뀜
BF=K.BF
HAND,ELR,ELL=(51,58),(42,64),(60,64)
ANG,LS,DY=90,14,0
body0,cape0=BF.body_base()
layers={'cape':BF.despeckle(K.cape_pose(cape0,DY,0,0)),'body':BF.despeckle(K.shift(body0,DY)),
        'arms':K.arms(HAND,ELR,ELL),'sword':BF.sword(HAND,ANG,LS)}
os.makedirs(f'{HERE}/layers',exist_ok=True)
f3=Image.new('RGBA',(104,104))
for n in ('cape','body','arms','sword'):
    layers[n].save(f'{HERE}/layers/{n}.png');f3.alpha_composite(layers[n])
f3.save(f'{HERE}/f3_fixed.png')
fx=Image.open(f'{HERE}/fx_white_from_gen.png').convert('RGBA');p=fx.load()
for y in range(104):
    for x in range(104):
        if p[x,y][3]: p[x,y]=(253,230,189,255)
fx.save(f'{HERE}/layers/fx_white.png')
withfx=f3.copy();withfx.alpha_composite(fx);withfx.save(f'{HERE}/f3_fixed_with_fx.png')
# 2→3→4 (gen1 → 수정 3 → gen3), 16fps 같은 박자
R=os.path.join(HERE,'..','raw2')
seq=[Image.open(f'{R}/frame_1.png').convert('RGBA'),f3,Image.open(f'{R}/frame_3.png').convert('RGBA')]
def gif(frames,name):
    bg=[Image.alpha_composite(Image.new('RGBA',(104,104),(40,40,48,255)),f).resize((416,416),Image.NEAREST) for f in frames]
    bg[0].save(f'{HERE}/{name}',save_all=True,append_images=bg[1:],duration=[62]*len(bg),loop=0,disposal=2)
gif(seq,'seq_234_nofx_16fps_x4.gif')
gif([seq[0],withfx,seq[2]],'seq_234_fx_16fps_x4.gif')
s=6;W=104*s;im=Image.new('RGBA',(W*4,W+20),(40,40,48,255));d=ImageDraw.Draw(im)
for i,(f,n) in enumerate([(seq[0],'2 (gen1)'),(f3,'3 fixed, no fx'),(seq[2],'4 (gen3)'),(withfx,'3 + fx layer')]):
    im.alpha_composite(f.resize((W,W),Image.NEAREST),(i*W,20));d.text((i*W+4,4),n,fill=(255,255,0,255))
    d.line([i*W+52*s,20,i*W+52*s,20+W],fill=(60,120,255,255));d.line([i*W,20+94*s,i*W+W,20+94*s],fill=(60,120,255,255))
im.save(f'{HERE}/seq_234_compare_x6.png')
