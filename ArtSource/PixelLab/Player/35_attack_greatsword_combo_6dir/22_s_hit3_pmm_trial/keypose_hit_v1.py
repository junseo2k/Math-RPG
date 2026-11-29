"""11/25 높은 검(S1 v2)과 낮은 검(S3 v2) 사이 타격 키 포즈 한 장.
손이 이마→가슴으로 내려오는 순간: 손 턱 앞, 검끝이 카메라를 향해 화면상 짧게(아래쪽으로 9px), 잔상 없음."""
import os,sys
from PIL import Image,ImageDraw
import keypose_arms_v2 as K          # import 시 작업 폴더가 21_s_hit3_aseprite로 바뀜
BF=K.BF
HAND,ELR,ELL=(51,66),(43,71),(59,71) # 손 = 턱 아래(얼굴 가리지 않게), 팔꿈치는 어깨보다 조금 아래·바깥 → 어깨·팔꿈치·손이 / 모양으로 모임
ANG,LS,DY=268,9,1                    # 268° = 거의 아래, 정면 원근으로 짧음 / 윗몸 1px 내림(S1 0·S3 2 사이)
OUT='../22_s_hit3_pmm_trial/keypose_v2'
body0,cape0=BF.body_base()
c=Image.new('RGBA',(104,104))
for l in (BF.despeckle(K.cape_pose(cape0,DY,0,0.01)),BF.despeckle(K.shift(body0,DY)),K.arms(HAND,ELR,ELL),BF.sword(HAND,ANG,LS)):
    c.alpha_composite(l)
c.save(f'{OUT}/s_hit_v1.png')
# 번호 비교: 1 높은 검 → 2 타격 → 3 낮은 마무리 (x6 전신, 크롭 없음)
srcs=[('1 high (S1 v2)',f'{OUT}/s_01_v2.png'),('2 hit (new)',f'{OUT}/s_hit_v1.png'),('3 low finish (S3 v2)',f'{OUT}/s_03_v2.png')]
s=6;W=104*s;im=Image.new('RGBA',(W*3,W+20),(40,40,48,255));d=ImageDraw.Draw(im)
for i,(n,p) in enumerate(srcs):
    im.alpha_composite(Image.open(p).convert('RGBA').resize((W,W),Image.NEAREST),(i*W,20))
    d.text((i*W+4,4),n,fill=(255,255,0,255))
    d.rectangle([i*W+4*s,20+4*s,i*W+100*s,20+100*s],outline=(90,90,90,255))   # 4px 여백
    d.line([i*W+52*s,20,i*W+52*s,20+W],fill=(60,120,255,255));d.line([i*W,20+94*s,i*W+W,20+94*s],fill=(60,120,255,255))
im.save('../22_s_hit3_pmm_trial/keypose_3_compare_x6.png')
z=Image.new('RGBA',(3*40*10,60*10),(40,40,48,255))
for i,(_,p) in enumerate(srcs):
    z.alpha_composite(Image.open(p).convert('RGBA').crop((32,30,72,90)).resize((400,600),Image.NEAREST),(i*400,0))
z.save('../22_s_hit3_pmm_trial/keypose_3_zoom_x10.png')
