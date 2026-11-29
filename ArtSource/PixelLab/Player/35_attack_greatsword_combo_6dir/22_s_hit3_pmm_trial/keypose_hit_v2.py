"""11/25 2번 타격을 '실제로 내려치는 순간'으로 수정(v1 승인본은 보존).
v1 문제: 손 높이는 54→66→73으로 내려가는데 검 각도가 82°→268°→255°라 2번에서 다 돌아 버리고 2→3은 거의 안 바뀜.
v2: 1번→3번을 같은 비율 t=0.6으로 함께 보간. 검끝은 승인 검격(build_fx)처럼 화면 왼쪽(주손 쪽)으로 돌아 내려옴.
  손 (51,54)→(50,73) → (51,65) / 각도 82°→255°(반시계) → 210°(t=0.6의 186°는 수평이라 더 돌림) / 화면 길이 22→14 → 18 / 윗몸 0→2 → 1"""
import os,sys
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__))
import keypose_arms_v2 as K          # import 시 작업 폴더가 21_s_hit3_aseprite로 바뀜
BF=K.BF
HAND,ELR,ELL=(51,65),(43,70),(59,70)
ANG,LS,DY=210,18,1   # 186°(t=0.6)는 턱 높이 수평 → 옆베기·얼굴 가림이라 대각선 아래로
OUT=f'{HERE}/keypose_v2'
body0,cape0=BF.body_base()
c=Image.new('RGBA',(104,104))
for l in (BF.despeckle(K.cape_pose(cape0,DY,0,0.01)),BF.despeckle(K.shift(body0,DY)),K.arms(HAND,ELR,ELL),BF.sword(HAND,ANG,LS)):
    c.alpha_composite(l)
c.save(f'{OUT}/s_hit_v2.png')
srcs=[('1 high',f'{OUT}/approved_s_01_v2.png'),('2 hit v2 (new)',f'{OUT}/s_hit_v2.png'),('3 low finish',f'{OUT}/approved_s_03_v2.png'),('(ref) old hit v1',f'{OUT}/approved_s_hit_v1.png')]
s=6;W=104*s;im=Image.new('RGBA',(W*4,W+20),(40,40,48,255));d=ImageDraw.Draw(im)
for i,(n,p) in enumerate(srcs):
    im.alpha_composite(Image.open(p).convert('RGBA').resize((W,W),Image.NEAREST),(i*W,20));d.text((i*W+4,4),n,fill=(255,255,0,255))
    d.rectangle([i*W+4*s,20+4*s,i*W+100*s,20+100*s],outline=(90,90,90,255))
    d.line([i*W+52*s,20,i*W+52*s,20+W],fill=(60,120,255,255));d.line([i*W,20+94*s,i*W+W,20+94*s],fill=(60,120,255,255))
im.save(f'{HERE}/keypose_hit_v2_compare_x6.png')
z=Image.new('RGBA',(4*44*10,60*10),(40,40,48,255))
for i,(_,p) in enumerate(srcs): z.alpha_composite(Image.open(p).convert('RGBA').crop((28,30,72,90)).resize((440,600),Image.NEAREST),(i*440,0))
z.save(f'{HERE}/keypose_hit_v2_zoom_x10.png')
fr=[Image.alpha_composite(Image.new('RGBA',(104,104),(40,40,48,255)),Image.open(p).convert('RGBA')).resize((416,416),Image.NEAREST) for _,p in srcs[:3]]
fr[0].save(f'{HERE}/keypose_123_v2_16fps_x4.gif',save_all=True,append_images=fr[1:],duration=[62]*3,loop=0,disposal=2)
