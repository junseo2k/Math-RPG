"""남쪽 3타 밑그림 10장: 몸·팔·검·망토를 따로 만든다(Aseprite 레이어용)."""
import math,os
from PIL import Image
IDLE='../04_ws_pmm/inputs/s_idle_104.png'
TMP='C:/aseprite_tmp/s_hit3'
BLK,ARM_D,GOLD,GOLD_L=(0,0,0,255),(54,46,37,255),(195,150,80,255),(252,219,109,255)
DARK,MID,LIGHT=(107,115,107,255),(165,168,167,255),(187,190,190,255)
GUARD,GUARD_D,GRIP=(204,161,82,255),(141,89,40,255),(62,48,34,255)
HIP=80; SH_R,SH_L=(45,68),(58,68)   # 화면 왼쪽 = 해부학적 오른어깨(주손)
red=lambda c: c[3]>0 and c[0]>=30 and c[1]<=0.45*c[0] and c[2]<=0.6*c[0]
lowsat=lambda c: max(c[:3])-min(c[:3])<50 and sum(c[:3])/3>70
# k: (손, 칼 각도, 화면상 검 길이, 윗몸 내림, 검 위치 'back'=머리 뒤 / 'front')
POSE={1:((52,47),82,22,0,'back'),     # 높은 검(2타 끝 임시 연결)
      2:((53,45),96,20,0,'back'),     # 더 들어 올림(예비 동작)
      3:((50,73),255,14,2,'front'),   # 타격 후보: 앞으로 끌어내림, 검끝이 카메라 쪽 → 짧음
      4:((49,80),242,16,4,'front'),   # 가장 낮음
      5:((49,81),238,16,4,'front'),
      6:((49,80),236,16,3,'front'),
      7:((50,79),250,16,3,'front'),
      8:((51,77),300,18,2,'front'),   # 들기 시작(검끝이 앞→오른쪽으로)
      9:((52,74),0,28,1,'front'),
      10:((53,72),45,33,0,'front')}   # idle 쪽
ELB={1:7,2:7,3:4,4:3,5:3,6:3,7:3,8:3,9:3,10:2}
CAPE_LAG={1:0,2:0,3:0,4:2,5:4,6:4,7:3,8:3,9:2,10:1}  # 끝단은 한 박자 늦게 내려옴
CAPE_FLARE={1:0,2:0,3:0.02,4:0.07,5:0.05,6:0.03,7:0.02,8:0.01,9:0,10:0}

def split_idle():
    im=Image.open(IDLE).convert('RGBA');p=im.load()
    body=Image.new('RGBA',im.size);cape=Image.new('RGBA',im.size);b=body.load();c=cape.load()
    for y in range(104):
        for x in range(104):
            v=p[x,y]
            if not v[3]: continue
            if 50<=y<=72 and x>=53 and lowsat(v): continue          # idle 검날
            if red(v): c[x,y]=v
            elif 47<=x<=59 and 67<=y<=76: b[x,y]=ARM_D  # 구운 팔 자리를 갑옷 어두운색으로
            else: b[x,y]=v
    return body,cape
def shift(im,dy,below_hip_fixed=True):
    out=Image.new('RGBA',im.size);s=im.load();o=out.load()
    for y in range(104):
        for x in range(104):
            v=s[x,y]
            if not v[3]: continue
            if below_hip_fixed and y>=HIP: o[x,y]=v
    for y in range(104):
        for x in range(104):
            v=s[x,y]
            if v[3] and (y<HIP or not below_hip_fixed) and 0<=y+dy<104: o[x,y+dy]=v
    return out
def cape_pose(cape,dy,lag,flare):
    # 어깨(y<=70)는 몸과 같이, 끝단으로 갈수록 lag만큼 덜 내려감, 옆으로 퍼짐
    out=Image.new('RGBA',cape.size);s=cape.load();o=out.load();CX=51
    for Y in range(104):
        t=max(0,min(1,(Y-70)/18)); d=dy-lag*t; k=1+flare*t
        for X in range(104):
            x=CX+(X-CX)/k; y=Y-d
            xi,yi=int(round(x)),int(round(y))
            if 0<=xi<104 and 0<=yi<104 and s[xi,yi][3]: o[X,Y]=s[xi,yi]
    return out
def line_px(a,b,w):
    (x0,y0),(x1,y1)=a,b;n=int(max(abs(x1-x0),abs(y1-y0)))+1;pts=set()
    for i in range(n+1):
        t=i/max(1,n);x=x0+(x1-x0)*t;y=y0+(y1-y0)*t
        for dx in range(-w,w+1):
            for dy in range(-w,w+1):
                if dx*dx+dy*dy<=w*w+0.5: pts.add((int(round(x+dx)),int(round(y+dy))))
    return pts
GOLD_D=(174,120,58,255)
def arms(hand,dy,E):
    im=Image.new('RGBA',(104,104));p=im.load()
    for sh,side in ((SH_L,1),(SH_R,-1)):   # 먼 팔(왼팔) 먼저, 주손(오른팔)이 앞
        s=(sh[0],sh[1]+dy);e=(s[0]+side*E,(s[1]+hand[1])/2)
        fill=line_px(s,e,1)|line_px(e,hand,1)
        core=line_px(s,e,0)|line_px(e,hand,0)
        for x,y in fill:
            if 0<=x<104 and 0<=y<104: p[x,y]=GOLD_D
        for x,y in core:
            if 0<=x<104 and 0<=y<104: p[x,y]=GOLD
    hx,hy=hand
    for x in range(hx-1,hx+2):
        for y in range(hy-1,hy+2): p[x,y]=ARM_D
    return im
def sword(hand,ang,L):
    im=Image.new('RGBA',(104,104));p=im.load()
    a=math.radians(ang);ax,ay=math.cos(a),-math.sin(a);nx,ny=ay,-ax
    gs=min(1,L/33)  # 짧아질 때 가드·자루도 조금 줄임
    for y in range(104):
        for x in range(104):
            px,py=x-hand[0],y-hand[1];u=px*ax+py*ay;v=px*nx+py*ny
            if -4*gs<=u<2 and abs(v)<=1.0: p[x,y]=GRIP
            elif 2<=u<4 and abs(v)<=3.4: p[x,y]=GUARD if v<=0 else GUARD_D
            elif 4<=u<=L:
                hw=2.5*min(1,(L-u)/3+0.35)
                if abs(v)<=hw: p[x,y]=DARK if v>0.7 else MID if v>-0.5 else LIGHT
    return im
if __name__=='__main__':
    os.makedirs(TMP,exist_ok=True)
    body0,cape0=split_idle()
    layers={'cape':[],'body':[],'sword_back':[],'arms':[],'sword_front':[]}
    for k in range(1,11):
        hand,ang,L,dy,where=POSE[k]
        layers['cape'].append(cape_pose(cape0,dy,CAPE_LAG[k],CAPE_FLARE[k]))
        layers['body'].append(shift(body0,dy))
        sw=sword(hand,ang,L);empty=Image.new('RGBA',(104,104))
        layers['sword_back'].append(sw if where=='back' else empty)
        layers['sword_front'].append(sw if where=='front' else empty)
        layers['arms'].append(arms(hand,dy,ELB[k]))
    comp=[]
    for i in range(10):
        c=Image.new('RGBA',(104,104))
        for n in ('cape','sword_back','body','arms','sword_front'): c.alpha_composite(layers[n][i])
        comp.append(c)
    for n,fr in layers.items():
        os.makedirs(f'layers/{n}',exist_ok=True)
        for i,f in enumerate(fr): f.save(f'layers/{n}/{i+1:02d}.png')
    s=4;st=Image.new('RGBA',(104*s*10,104*s),(40,40,48,255))
    for i,c in enumerate(comp): st.alpha_composite(c.resize((104*s,104*s),Image.NEAREST),(i*104*s,0))
    st.save('draft_strip_x4.png')
