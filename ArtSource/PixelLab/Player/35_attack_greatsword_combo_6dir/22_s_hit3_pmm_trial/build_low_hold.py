"""11/25 f6~f8(낮게 체중 받기)을 f5(승인 낮은 마무리 S3 v2)와 같은 로컬 부품으로 다시 그림 → assembly_v2.
생성 C1~C3은 가슴이 금색 깃·허리띠라 f5→f6에서 그림체가 튐(사용자 '그림체 차이부터', 'f6~f8 로컬로 다시').
값은 11/24 승인 밑그림 S4~S7(손 더 내려감·윗몸 3~4px·망토 끝 늦게)을 S3 v2 기준으로 옮김. 나머지 프레임은 assembly_v1 그대로."""
import os,shutil,json
from PIL import Image,ImageDraw
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
import keypose_arms_v2 as K          # import 시 작업 폴더가 21_s_hit3_aseprite로 바뀜
BF=K.BF
# f: (손, 오른팔꿈치, 왼팔꿈치, 검 각도, 화면 길이, 윗몸 내림, 망토 끝 지연, 망토 펼침)
LOW={6:((49,77),(45,75),(55,75),245,15,3,2,0.07),
     7:((49,79),(45,76),(55,76),240,16,4,4,0.05),
     8:((49,78),(45,76),(55,76),242,16,3,4,0.03)}
body0,cape0=BF.body_base()
SH0=(K.SH_R,K.SH_L)
V1,V2=f'{HERE}/assembly_v1/frames',f'{HERE}/assembly_v2/frames'
os.makedirs(V2,exist_ok=True);os.makedirs(f'{HERE}/assembly_v2/layers',exist_ok=True)
for i in range(1,13): shutil.copy(f'{V1}/frame_{i:02d}.png',f'{V2}/frame_{i:02d}.png')
for f,(hand,er,el,ang,Ls,dy,lag,flare) in LOW.items():
    d=dy-2                                    # f5(S3 v2, 윗몸 2) 대비 어깨를 같이 내림
    K.SH_R,K.SH_L=(SH0[0][0],SH0[0][1]+d),(SH0[1][0],SH0[1][1]+d)
    L=[('cape',BF.despeckle(K.cape_pose(cape0,dy,lag,flare))),('body',BF.despeckle(K.shift(body0,dy))),
       ('arms',K.arms(hand,er,el)),('sword',BF.sword(hand,ang,Ls))]
    c=Image.new('RGBA',(104,104))
    for n,l in L: c.alpha_composite(l);l.save(f'{HERE}/assembly_v2/layers/f{f:02d}_{n}.png')
    c.save(f'{V2}/frame_{f:02d}.png')
K.SH_R,K.SH_L=SH0
plan=json.load(open(f'{HERE}/assembly_v1/plan.json',encoding='utf-8'))
for p in plan:
    if p['frame'] in ('f6','f7','f8'): p['source']='local low hold (build_low_hold.py)';p['file']=f'assembly_v2/frames/frame_{p["frame"][1:].zfill(2)}.png'
json.dump(plan,open(f'{HERE}/assembly_v2/plan.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
fr=[Image.open(f'{V2}/frame_{i:02d}.png').convert('RGBA') for i in range(1,13)]
sheet=Image.new('RGBA',(1248,104))
for i,f in enumerate(fr): sheet.alpha_composite(f,(i*104,0))
sheet.save(f'{HERE}/assembly_v2/s_hit3_12f_sheet.png')
g=[Image.alpha_composite(Image.new('RGBA',(104,104),(40,40,48,255)),f).resize((416,416),Image.NEAREST) for f in fr]
g[0].save(f'{HERE}/assembly_v2/s_hit3_body_16fps_x4.gif',save_all=True,append_images=g[1:],duration=[60,60,70,60,60,70,60,60,70,60,60,60],loop=0,disposal=2)
g[0].save(f'{HERE}/assembly_v2/s_hit3_body_4fps_x4.gif',save_all=True,append_images=g[1:],duration=250,loop=0,disposal=2)
s=7;cw,ch=44,48;z=Image.new('RGBA',(cw*s*6,(ch*s+16)*2),(40,40,48,255));dr=ImageDraw.Draw(z)
for i,f in enumerate(fr):
    x,y=(i%6)*cw*s,(i//6)*(ch*s+16)
    z.alpha_composite(f.crop((30,40,74,88)).resize((cw*s,ch*s),Image.NEAREST),(x,y+16));dr.text((x+3,y+2),f'f{i+1} '+plan[i]['source'][:22],fill=(255,255,0,255))
z.save(f'{HERE}/assembly_v2/hands_check_x7.png')
# 검사: 크기·알파·색 수·이웃 차이·상체 갈색 비율
A=[np.array(f).astype(int) for f in fr];cols=set()
for i,a in enumerate(A):
    al=a[:,:,3];cols|={tuple(v) for v in a[:,:,:3][al>0]};ys,xs=np.nonzero(al)
    r=a[66:81,36:67];m=r[:,:,3]>0;e=((r[:,:,:3]==(54,46,37)).all(2)&m).sum()
    nb=(np.abs(A[i]-A[i-1]).sum(2)>0).sum() if i else 0
    print(f'f{i+1:02d} bbox y{ys.min()}-{ys.max()} alpha{sorted(np.unique(al).tolist())} brown={e} diff_prev={nb}')
print('sheet',sheet.size,'colors',len(cols))
