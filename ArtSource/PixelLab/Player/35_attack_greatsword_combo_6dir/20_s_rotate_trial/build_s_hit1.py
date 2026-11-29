"""남쪽 1타 8장: f1=idle, f2~f3=idle 몸+칼 다시 그림, f4=승인본, f5~f8=f4 몸+칼 다시 그림."""
import math
from PIL import Image
IDLE='../04_ws_pmm/inputs/s_idle_104.png'; F4='approved_s_hit1_f4.png'
DARK,MID,LIGHT=(107,115,107,255),(165,168,167,255),(187,190,190,255)
GOLD,GOLD_D,GRIP=(204,161,82,255),(141,89,40,255),(62,48,34,255)
L,HALF=33,2.5
# 각도(도, 위=+), 손 위치. idle 45°, f4 156°
# k: (칼 각도, 몸, 윗몸 내림 dy, 윗몸 옆 이동 dx, 망토 휘날림)
POSE={2:(25,'idle',1,0,None),3:(5,'idle',2,1,None),5:(200,'f4',2,0,0.38),6:(214,'f4',2,0,0.3),7:(211,'f4',1,0,0.2),8:(208,'f4',0,0,0.12)}
HIP=80
OUT='s_hit1_v2'
PIVOT={'idle':(53,72),'f4':(40,72)}
lowsat=lambda R,G,B: max(R,G,B)-min(R,G,B)<50

def strip_idle():
    im=Image.open(IDLE).convert('RGBA');p=im.load()
    for y in range(40,73):
        for x in range(53,90):
            R,G,B,A=p[x,y]
            if A and lowsat(R,G,B) and (R+G+B)/3>70: p[x,y]=(0,0,0,0)
    return im
def strip_f4(src=F4):
    im=(Image.open(src) if isinstance(src,str) else src).convert('RGBA');p=im.load()
    for y in range(104):
        for x in range(0,40):
            R,G,B,A=p[x,y]
            if not A: continue
            if x<=36 or (x<=38 and y<=69) or lowsat(R,G,B) and (R+G+B)/3>100 or (R>150 and G>100 and B<130 and x<=39 and y>=58): p[x,y]=(0,0,0,0)
    return im

def sword(ang,piv):
    a=math.radians(ang);ax,ay=math.cos(a),-math.sin(a);nx,ny=ay,-ax  # 왼쪽 법선 = 어두운 날
    out={}
    for y in range(104):
        for x in range(104):
            px,py=x-piv[0],y-piv[1];u=px*ax+py*ay;v=px*nx+py*ny
            if -3<=u<2 and abs(v)<=1.0: out[x,y]=(GRIP,False)
            elif 2<=u<4 and abs(v)<=3.4: out[x,y]=((GOLD if v<=0 else GOLD_D),True)
            elif 4<=u<=L:
                hw=HALF*min(1,(L-u)/3+0.35)
                if abs(v)<=hw: out[x,y]=((DARK if v>0.7 else MID if v>-0.5 else LIGHT),True)
    return out

red=lambda R,G,B,A: A>0 and R>=30 and G<=0.45*R and B<=0.6*R
def dip(im,dy,dx):
    # 다리(엉덩이 아래, 망토 제외)는 그대로, 윗몸·망토만 내리고 옮김 → 무릎 굽힘
    if not dy and not dx: return im
    W,H=im.size;src=im.load();out=Image.new('RGBA',(W,H));o=out.load()
    for y in range(H):
        for x in range(W):
            if src[x,y][3] and y>=HIP and not red(*src[x,y]): o[x,y]=src[x,y]
    for y in range(H):
        for x in range(W):
            v=src[x,y]
            if v[3] and (y<HIP or red(*v)) and 0<=x+dx<W and 0<=y+dy<H: o[x+dx,y+dy]=v
    return out
def compose(body,ang,piv):
    im=body.copy();p=im.load()
    for (x,y),(c,top) in sword(ang,piv).items():
        if top or p[x,y][3]==0: p[x,y]=c
    return im

if __name__=='__main__':
    import fix_cape_swing
    frames={1:Image.open(IDLE).convert('RGBA'),4:Image.open(F4).convert('RGBA')}
    for k,(ang,b,dy,dx,shear) in POSE.items():
        body=strip_idle() if b=='idle' else strip_f4(fix_cape_swing.make(shear))
        px,py=PIVOT[b]
        frames[k]=compose(dip(body,dy,dx),ang,(px+dx,py+dy))
    import os;os.makedirs(OUT,exist_ok=True)
    for k in range(1,9): frames[k].save(f'{OUT}/frame_{k:02d}.png')
    sheet=Image.new('RGBA',(104*8,104))
    for k in range(1,9): sheet.alpha_composite(frames[k],((k-1)*104,0))
    sheet.save(OUT+'/s_hit1_8f.png')
    bg=lambda im,s:(lambda o:(o.alpha_composite(im.resize((104*s,104*s),Image.NEAREST)),o)[1])(Image.new('RGBA',(104*s,104*s),(40,40,48,255)))
    g=[bg(frames[k],4).convert('P',palette=Image.ADAPTIVE) for k in range(1,9)]
    g[0].save(OUT+'/s_hit1_16fps_x4.gif',save_all=True,append_images=g[1:],duration=62,loop=0)
    g4=[bg(frames[k],4).convert('P',palette=Image.ADAPTIVE) for k in range(1,9)]
    g4[0].save(OUT+'/s_hit1_4fps_x4.gif',save_all=True,append_images=g4[1:],duration=250,loop=0)
    strip=Image.new('RGBA',(312*8,312),(40,40,48,255))
    for k in range(1,9): strip.alpha_composite(frames[k].resize((312,312),Image.NEAREST),((k-1)*312,0))
    strip.save(OUT+'/s_hit1_strip_x3.png')
