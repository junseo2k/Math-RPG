"""11/25 assembly_v4: 마지막 프레임(f12 남쪽 idle) 기준으로 망토·태양 장식 맞춤.
- 로컬 f1~f8: 승인 값 그대로 다시 만들고(f1·f3·f5는 승인본과 픽셀 동일 확인), idle 어깨 망토(어깨 위 붉은 천)를 팔 위에 덮음.
  f4는 생성 B3 대신 로컬(타격→낮은 마무리 사이)로 만듦 — 망토·장식을 같은 레이어로 맞추려고.
- 태양 장식: 서쪽 승인 모양(구슬 21px + 상하좌우 3칸·대각 2칸 빛줄기) 고정, 해부학적 왼어깨(화면 오른쪽) 망토 붙는 곳.
  검날(회색 3색)은 장식 위에 다시 그림. f9~f12(생성 C5~C7·idle)도 같은 장식만 얹음(idle 원본 파일은 안 바꿈)."""
import os,json
from PIL import Image,ImageDraw
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
import keypose_arms_v2 as K          # import 시 작업 폴더가 21_s_hit3_aseprite로 바뀜
BF=K.BF
OUT=f'{HERE}/assembly_v4';os.makedirs(f'{OUT}/frames',exist_ok=True);os.makedirs(f'{OUT}/layers',exist_ok=True)
J,A_,C_,B_,L_=(253,230,189,255),(252,219,109,255),(174,120,58,255),(145,81,27,255),(210,168,85,255)
SUN={(0,0):J,(-1,0):A_,(0,-1):A_,(0,1):A_,(-1,-1):A_,(-1,1):A_,(1,0):C_,(1,-1):B_,(1,1):B_,(0,-2):C_,(0,2):C_}
for i,c in zip((3,4,5),(L_,C_,B_)): SUN[0,-i]=c;SUN[0,i]=c        # 위아래 빛줄기 그대로
for i,c in zip((2,3,4),(L_,C_,B_)): SUN[i,0]=c                   # 바깥쪽만(몸 쪽은 가려짐)
SUN[2,-2]=L_;SUN[2,2]=L_                                         # 바깥 대각선 1칸
SUN_AT=(60,68)                         # 화면 오른쪽 어깨 바깥 옆면(해부학적 왼어깨, 망토 붙는 곳)
BLADE={(107,115,107),(165,168,167),(187,190,190)}
def sun_layer(cx,cy):
    im=Image.new('RGBA',(104,104));p=im.load()
    for (dx,dy),c in SUN.items(): p[cx+dx,cy+dy]=c
    return im
LEG_TOP,MID=80,50
# f: (발 바깥 이동 px, 앞발(화면 오른쪽=해부학적 왼발) 아래로 px) — 서쪽 3타: 1 좁게, 2~7 넓게, 8 이후 모음
SPREAD={1:(0,0),2:(2,0),3:(6,1),4:(7,2),5:(7,2),6:(7,2),7:(7,2),8:(6,2),9:(4,1),10:(2,1),11:(1,0),12:(0,0)}
def spread(im,s,fd,skip=None):
    """허리 아래 픽셀을 역매핑으로 벌림. t=0(허리)→1(발). skip: 옮기지 않을 픽셀(검날 등) 마스크."""
    if s==0 and fd==0: return im
    src=im.load();out=im.copy();o=out.load()
    for y in range(LEG_TOP,104):
        for x in range(104):
            if skip is None or not skip[y][x]: o[x,y]=(0,0,0,0)
    for Y in range(LEG_TOP,104):
        for X in range(104):
            for side in (-1,1):
                t=(Y-LEG_TOP)/(94-LEG_TOP)
                yy=Y-(round(fd*t) if side>0 else 0)
                if yy<LEG_TOP: continue
                t=min(1,(yy-LEG_TOP)/(94-LEG_TOP))
                xx=X-side*round(s*t)
                if not(0<=xx<104 and 0<=yy<104): continue
                if (xx<MID if side<0 else xx>=MID) and src[xx,yy][3] and (skip is None or not skip[yy][xx]):
                    o[X,Y]=src[xx,yy]
    return out
def mantle(cape,dy):
    """어깨 위 붉은 천만: y≤73(윗몸 내림만큼 아래로), 가슴판 가운데(x46~55)는 제외."""
    m=Image.new('RGBA',(104,104));p=cape.load();q=m.load()
    for y in range(104):
        for x in range(104):
            if p[x,y][3] and y<=73+dy and not 46<=x<=55: q[x,y]=p[x,y]
    return m
# f: (손, 오른팔꿈치, 왼팔꿈치, 검 각도, 화면 길이, 윗몸, 망토 지연, 망토 펼침, 검 위치, 어깨 따라 내림)
P={1:((51,54),(41,61),(61,61),82,22,0,0,0,'back',0),
   2:((51,58),(42,64),(60,64),90,14,0,0,0,'front',0),
   3:((51,65),(43,70),(59,70),210,18,1,0,0.01,'front',0),
   4:((50,70),(44,71),(57,71),235,16,2,1,0.03,'front',0),
   5:((50,73),(45,72),(55,72),255,14,2,0,0.02,'front',0),
   6:((49,77),(45,75),(55,75),245,15,3,2,0.07,'front',1),
   7:((49,79),(45,76),(55,76),240,16,4,4,0.05,'front',2),
   8:((49,78),(45,76),(55,76),242,16,3,4,0.03,'front',1)}
APPROVED={1:'approved_s_01_v2.png',3:'approved_s_hit_v2.png',5:'approved_s_03_v2.png'}
body0,cape0=BF.body_base();SH0=(K.SH_R,K.SH_L);frames=[];src=[]
for f,(hand,er,el,ang,Ls,dy,lag,flare,where,shd) in P.items():
    K.SH_R,K.SH_L=(SH0[0][0],SH0[0][1]+shd),(SH0[1][0],SH0[1][1]+shd)
    sp=SPREAD[f];cape=spread(BF.despeckle(K.cape_pose(cape0,dy,lag,flare)),*sp);body=spread(BF.despeckle(K.shift(body0,dy)),*sp)
    arms=K.arms(hand,er,el);sw=BF.sword(hand,ang,Ls)
    base=Image.new('RGBA',(104,104))
    for l in ([cape,sw,body,arms] if where=='back' else [cape,body,arms,sw]): base.alpha_composite(l)
    if f in APPROVED:
        same=SPREAD[f]!=(0,0) or np.array_equal(np.array(base),np.array(Image.open(f'{HERE}/keypose_v2/{APPROVED[f]}').convert('RGBA')))
        print(f'f{f} 승인본과 동일(하체 벌린 프레임은 비교 생략): {same}')
    L=[('cape',cape)]+([('sword',sw)] if where=='back' else [])+[('body',body),('arms',arms),('mantle',mantle(cape,dy)),('sun',sun_layer(SUN_AT[0],SUN_AT[1]+dy))]+([('sword',sw)] if where=='front' else [])
    c=Image.new('RGBA',(104,104))
    for n,l in L: c.alpha_composite(l);l.save(f'{OUT}/layers/f{f:02d}_{n}.png')
    frames.append(c);src.append('local'+(' (approved pose)' if f in APPROVED else ''))
K.SH_R,K.SH_L=SH0
for f,p in ((9,'seg/C_5.png'),(10,'seg/C_6.png'),(11,'seg/C_7.png'),(12,'keypose_v2/idle_s_104.png')):
    b0=Image.open(f'{HERE}/{p}').convert('RGBA');a0=np.array(b0)
    sk=[[tuple(a0[y,x,:3]) in BLADE and a0[y,x,3]>0 for x in range(104)] for y in range(104)]
    b=spread(b0,*SPREAD[f],skip=sk);a=np.array(b)
    c=b.copy();c.alpha_composite(sun_layer(*SUN_AT));o=np.array(c)
    blade=np.array([[tuple(a[y,x,:3]) in BLADE and a[y,x,3]>0 for x in range(104)] for y in range(104)])
    o[blade]=a[blade];c=Image.fromarray(o)
    sun_layer(*SUN_AT).save(f'{OUT}/layers/f{f:02d}_sun.png');frames.append(c);src.append(p+' + sun')
for i,c in enumerate(frames): c.save(f'{OUT}/frames/frame_{i+1:02d}.png')
json.dump([{'frame':f'f{i+1}','source':s} for i,s in enumerate(src)],open(f'{OUT}/plan.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
sheet=Image.new('RGBA',(1248,104))
for i,c in enumerate(frames): sheet.alpha_composite(c,(i*104,0))
sheet.save(f'{OUT}/s_hit3_12f_sheet.png')
g=[Image.alpha_composite(Image.new('RGBA',(104,104),(40,40,48,255)),c).resize((416,416),Image.NEAREST) for c in frames]
g[0].save(f'{OUT}/s_hit3_body_16fps_x4.gif',save_all=True,append_images=g[1:],duration=[60,60,70,60,60,70,60,60,70,60,60,60],loop=0,disposal=2)
g[0].save(f'{OUT}/s_hit3_body_4fps_x4.gif',save_all=True,append_images=g[1:],duration=250,loop=0,disposal=2)
s=7;cw,ch=44,48;z=Image.new('RGBA',(cw*s*6,(ch*s+16)*2),(40,40,48,255));dr=ImageDraw.Draw(z)
for i,c in enumerate(frames):
    x,y=(i%6)*cw*s,(i//6)*(ch*s+16)
    z.alpha_composite(c.crop((30,40,74,88)).resize((cw*s,ch*s),Image.NEAREST),(x,y+16));dr.text((x+3,y+2),f'f{i+1} {src[i][:24]}',fill=(255,255,0,255))
z.save(f'{OUT}/check_x7.png')
A=[np.array(c).astype(int) for c in frames];cols=set()
for i,a in enumerate(A):
    al=a[:,:,3];cols|={tuple(v) for v in a[:,:,:3][al>0]};ys,xs=np.nonzero(al)
    nb=(np.abs(A[i]-A[i-1]).sum(2)>0).sum() if i else 0
    print(f'f{i+1:02d} bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} alpha{sorted(np.unique(al).tolist())} diff_prev={nb}')
print('sheet',sheet.size,'colors',len(cols))
