"""11/25 assembly_v6 = v5 + 사용자 '검 더 내려찍는 느낌': 타격부터 검을 더 아래로 세움(f3 210→225°, f4 235→255°, f5 255→262°),
검을 길게 보여 검끝이 발 근처까지(18~19px), f4에서 윗몸 1px 더 눌림. 잔상 경로도 새 각도를 따름.
(이하 v5 설명)
1) 다리: 옆으로 벌리지 말고 앞뒤로. 서쪽처럼 오른발 앞·왼발 뒤 → 남쪽에선 해부학적 오른발(화면 왼쪽)이 앞(화면 아래),
   왼발(화면 오른쪽)이 뒤(화면 위). 허리 아래를 다리별로 세로로 늘이고/줄여 발끝을 옮김. 옆 벌림은 1px만.
2) 태양 문양: 더 옆모습 — 세로 렌즈(가운데 5칸 + 바깥 테두리 3칸), 빛줄기는 위아래 2칸·바깥 2칸만, 어깨 바깥 (61,68).
3) 검 잔상: 서쪽 3타처럼 타격 f3에 큰 초승달, f4에 짧은 잔상. 불투명(알파 255), 크림 fde6bd 바깥 + 회색 bbbebe 안쪽. 별도 레이어.
그 밖(승인 포즈 값, 어깨 망토, 생성 f9~f11, idle f12)은 v3/v4와 같음."""
import os,json,math
from PIL import Image,ImageDraw
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
import keypose_arms_v2 as K          # import 시 작업 폴더가 21_s_hit3_aseprite로 바뀜
BF=K.BF
OUT=f'{HERE}/assembly_v6'
for d in ('frames','layers','frames_fx'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
J,A_,C_,B_,L_=(253,230,189,255),(252,219,109,255),(174,120,58,255),(145,81,27,255),(210,168,85,255)
GRAY=(187,190,190,255)
# 옆에서 본 태양: x0 = 구슬 가운데 줄(5칸), x+1 = 바깥 테두리(3칸)
SUN={(0,-2):C_,(0,-1):A_,(0,0):J,(0,1):A_,(0,2):C_,(1,-1):B_,(1,0):C_,(1,1):B_,
     (0,-3):L_,(0,-4):C_,(0,3):L_,(0,4):C_,(2,0):L_,(3,0):C_}
SUN_AT=(61,68)
BLADE={(107,115,107),(165,168,167),(187,190,190)}
def sun_layer(cx,cy):
    im=Image.new('RGBA',(104,104));p=im.load()
    for (dx,dy),c in SUN.items(): p[cx+dx,cy+dy]=c
    return im
def mantle(cape,dy):
    m=Image.new('RGBA',(104,104));p=cape.load();q=m.load()
    for y in range(104):
        for x in range(104):
            if p[x,y][3] and y<=73+dy and not 46<=x<=55: q[x,y]=p[x,y]
    return m
LEG_TOP,MID=82,50
# f: (앞발=화면 왼쪽 아래로, 뒷발=화면 오른쪽 위로, 옆 벌림)
STRIDE={1:(0,0,0),2:(1,1,0),3:(3,2,1),4:(4,3,1),5:(4,3,1),6:(4,3,1),7:(4,3,1),8:(3,2,1),9:(2,2,1),10:(1,1,0),11:(0,1,0),12:(0,0,0)}
def stride(im,fw,bk,sp,skip=None):
    """허리 아래를 다리별로 세로 늘이기(앞발)·줄이기(뒷발) + 옆 벌림 sp. 역매핑."""
    if (fw,bk,sp)==(0,0,0): return im
    src=im.load();out=im.copy();o=out.load()
    for y in range(LEG_TOP,104):
        for x in range(104):
            if skip is None or not skip[y][x]: o[x,y]=(0,0,0,0)
    for side,foot in ((-1,94+fw),(1,94-bk)):
        k=(94-LEG_TOP)/(foot-LEG_TOP)
        for Y in range(LEG_TOP,104):
            yy=LEG_TOP+round((Y-LEG_TOP)*k)
            if not LEG_TOP<=yy<104: continue
            t=min(1,(yy-LEG_TOP)/(94-LEG_TOP))
            for X in range(104):
                xx=X-side*round(sp*t)
                if not 0<=xx<104 or (xx>=MID if side<0 else xx<MID): continue
                v=src[xx,yy]
                if v[3] and (skip is None or not skip[yy][xx]) and not o[X,Y][3]: o[X,Y]=v
    return out
# 검 잔상: 검끝이 지나간 띠(바깥 크림·안쪽 회색), 가운데가 가장 두꺼운 초승달
def band(k0,k1,inner,outer,t_from=0.0,dy=0,cream_only=False):
    (h0,a0,L0),(h1,a1,L1)=k0,k1
    if a1<a0: a1+=360
    im=Image.new('RGBA',(104,104));p=im.load()
    for i in range(361):
        t=t_from+(1-t_from)*i/360
        hx=h0[0]+(h1[0]-h0[0])*t;hy=h0[1]+(h1[1]-h0[1])*t+dy
        a=math.radians(a0+(a1-a0)*t);L=L0+(L1-L0)*t;Lo=L*outer(t);w=t*(1-t)*4
        for r4 in range(int(L*inner*4),int(Lo*4)+1):
            r=r4/4;x=int(round(hx+math.cos(a)*r));y=int(round(hy-math.sin(a)*r))
            if not(0<=x<104 and 0<=y<104): continue
            f=(r-L*inner)/max(0.1,Lo-L*inner)
            if f<1-0.85*w: continue           # 가운데는 검날 안쪽까지 두껍게, 끝은 가늘게
            c=J if (f>0.8 or cream_only) else GRAY
            if not p[x,y][3] or c==J: p[x,y]=c
    return im
P={1:((51,54),(41,61),(61,61),82,22,0,0,0,'back',0),
   2:((51,58),(42,64),(60,64),90,14,0,0,0,'front',0),
   3:((51,65),(43,70),(59,70),225,19,1,0,0.01,'front',0),
   4:((50,71),(44,72),(57,72),255,19,3,1,0.04,'front',1),
   5:((50,73),(45,72),(55,72),262,18,2,0,0.02,'front',0),
   6:((49,77),(45,75),(55,75),258,17,3,2,0.07,'front',1),
   7:((49,79),(45,76),(55,76),255,16,4,4,0.05,'front',2),
   8:((49,78),(45,76),(55,76),255,16,3,4,0.03,'front',1)}
KEY=lambda f:(P[f][0],P[f][3],P[f][4])
FX={3:band(KEY(1),KEY(3),0.45,lambda t:1.2+0.15*math.sin(math.pi*t)),            # 큰 초승달(높은 검→타격), 검날에 붙게
    4:band(KEY(3),KEY(4),0.6,lambda t:1.2,t_from=0.2,cream_only=True)}           # 짧은 잔상(타격→다음 장 검을 따라)
body0,cape0=BF.body_base();SH0=(K.SH_R,K.SH_L);body_fr=[];fx_fr=[];src=[]
for f,(hand,er,el,ang,Ls,dy,lag,flare,where,shd) in P.items():
    K.SH_R,K.SH_L=(SH0[0][0],SH0[0][1]+shd),(SH0[1][0],SH0[1][1]+shd)
    st=STRIDE[f]
    cape=stride(BF.despeckle(K.cape_pose(cape0,dy,lag,flare)),*st);body=stride(BF.despeckle(K.shift(body0,dy)),*st)
    arms=K.arms(hand,er,el);sw=BF.sword(hand,ang,Ls)
    L=[('cape',cape)]+([('sword',sw)] if where=='back' else [])+[('body',body),('arms',arms),('mantle',mantle(cape,dy)),('sun',sun_layer(SUN_AT[0],SUN_AT[1]+dy))]
    c=Image.new('RGBA',(104,104))
    for n,l in L: c.alpha_composite(l);l.save(f'{OUT}/layers/f{f:02d}_{n}.png')
    cf=c.copy()
    if f in FX: cf.alpha_composite(FX[f]);FX[f].save(f'{OUT}/layers/f{f:02d}_fx.png')
    if where=='front':
        c.alpha_composite(sw);cf.alpha_composite(sw);sw.save(f'{OUT}/layers/f{f:02d}_sword.png')
    body_fr.append(c);fx_fr.append(cf);src.append('local')
K.SH_R,K.SH_L=SH0
for f,p in ((9,'seg/C_5.png'),(10,'seg/C_6.png'),(11,'seg/C_7.png'),(12,'keypose_v2/idle_s_104.png')):
    b0=Image.open(f'{HERE}/{p}').convert('RGBA');a0=np.array(b0)
    sk=[[tuple(a0[y,x,:3]) in BLADE and a0[y,x,3]>0 for x in range(104)] for y in range(104)]
    b=stride(b0,*STRIDE[f],skip=sk);a=np.array(b)
    c=b.copy();c.alpha_composite(sun_layer(*SUN_AT));o=np.array(c)
    bl=np.array([[tuple(a[y,x,:3]) in BLADE and a[y,x,3]>0 for x in range(104)] for y in range(104)]);o[bl]=a[bl]
    c=Image.fromarray(o);body_fr.append(c);fx_fr.append(c);src.append(p+' + sun')
for i in range(12):
    body_fr[i].save(f'{OUT}/frames/frame_{i+1:02d}.png');fx_fr[i].save(f'{OUT}/frames_fx/frame_{i+1:02d}.png')
json.dump([{'frame':f'f{i+1}','source':s,'stride(front_down,back_up,side)':STRIDE[i+1]} for i,s in enumerate(src)],open(f'{OUT}/plan.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
DUR=[60,60,70,60,60,70,60,60,70,60,60,60]
for name,fr in (('body',body_fr),('fx',fx_fr)):
    sh=Image.new('RGBA',(1248,104))
    for i,c in enumerate(fr): sh.alpha_composite(c,(i*104,0))
    sh.save(f'{OUT}/s_hit3_12f_{name}_sheet.png')
    g=[Image.alpha_composite(Image.new('RGBA',(104,104),(40,40,48,255)),c).resize((416,416),Image.NEAREST) for c in fr]
    g[0].save(f'{OUT}/s_hit3_{name}_16fps_x4.gif',save_all=True,append_images=g[1:],duration=DUR,loop=0,disposal=2)
    g[0].save(f'{OUT}/s_hit3_{name}_4fps_x4.gif',save_all=True,append_images=g[1:],duration=250,loop=0,disposal=2)
    s=5;cw,ch=64,80;im=Image.new('RGBA',(cw*s*6,(ch*s+14)*2),(40,40,48,255));dr=ImageDraw.Draw(im)
    for i,c in enumerate(fr):
        x,y=(i%6)*cw*s,(i//6)*(ch*s+14)
        im.alpha_composite(c.crop((20,20,84,100)).resize((cw*s,ch*s),Image.NEAREST),(x,y+14));dr.text((x+3,y+1),f'f{i+1}',fill=(255,255,0,255))
        dr.line([x,y+14+(94-20)*s,x+cw*s,y+14+(94-20)*s],fill=(60,120,255,255));dr.line([x+(52-20)*s,y+14,x+(52-20)*s,y+14+ch*s],fill=(60,120,255,255))
    im.save(f'{OUT}/check_{name}_x5.png')
    cols=set();bad=0
    for c in fr:
        a=np.array(c);cols|={tuple(v) for v in a[:,:,:3][a[:,:,3]>0]};bad+=((a[:,:,3]>0)&(a[:,:,3]<255)).sum()
    ys=[np.nonzero(np.array(c)[:,:,3])[0] for c in fr]
    print(name,'colors',len(cols),'semi-alpha px',bad,'top/bottom y',[ (int(y.min()),int(y.max())) for y in ys])
