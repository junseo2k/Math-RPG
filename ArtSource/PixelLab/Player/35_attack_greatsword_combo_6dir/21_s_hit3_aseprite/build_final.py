"""남쪽 3타 완성 도트: 승인 밑그림(build_layers.POSE·build_fx)을 기준으로 가슴 갑옷·팔·건틀릿을 idle 그림체(15색)로 다시 그린다."""
import math,os
from PIL import Image
import build_layers as BL
from build_layers import POSE,ELB,CAPE_LAG,CAPE_FLARE,shift,cape_pose,line_px
# idle 팔레트(15색)
A,B,C,D,E,F,G,H,I,J,K,L,M,N,O=[c+(255,) for c in [(252,219,109),(145,81,27),(174,120,58),(165,168,167),(54,46,37),(195,150,80),(107,115,107),(0,0,0),(187,190,190),(253,230,189),(217,198,159),(210,168,85),(64,11,24),(120,21,36),(91,86,66)]]
PAL={'A':A,'B':B,'C':C,'D':D,'E':E,'F':F,'G':G,'H':H,'I':I,'J':J,'K':K,'L':L,'M':M,'N':N,'O':O}
CHEST_X,CHEST_Y=41,66
CHEST=["....HFKKKKKKFH....",
       "..HAFHKKKKKKHFAH..",
       ".HAFFHHEKKEHHFFAH.",
       ".HFFCHEEHHEEHCFFH.",
       "HFFCHEEFEEFEEHCFFH",
       "HCCHEEFAEEAFEEHCCH",
       ".HHEEEFEEEEFEEEHH.",
       "..HEEEEHFFHEEEEH..",
       "..HEEEEHFFHEEEEH..",
       "..HEOEEEHHEEEOEH..",
       "..HHEEEEEEEEEEHH.."]
SH_R,SH_L=(43,69),(56,69)   # 화면 왼쪽 = 해부학적 오른어깨(주손)
def body_base():
    im=Image.open(BL.IDLE).convert('RGBA');p=im.load()
    body=Image.new('RGBA',im.size);cape=Image.new('RGBA',im.size);b=body.load();c=cape.load()
    for y in range(104):
        for x in range(104):
            v=p[x,y]
            if not v[3]: continue
            if 50<=y<=72 and x>=53 and BL.lowsat(v): continue
            if BL.red(v): c[x,y]=v
            elif CHEST_Y<=y<CHEST_Y+len(CHEST) and CHEST_X<=x<CHEST_X+18: continue
            else: b[x,y]=v
    for j,row in enumerate(CHEST):
        for i,ch in enumerate(row):
            if ch!='.': b[CHEST_X+i,CHEST_Y+j]=PAL[ch]
    return body,cape
def limb(p,a,b,r,cols,occupied):
    ax,ay=b[0]-a[0],b[1]-a[1];Ln=math.hypot(ax,ay) or 1;ux,uy=ax/Ln,ay/Ln;nx,ny=-uy,ux
    if nx+ny>0: nx,ny=-nx,-ny          # 법선이 왼쪽 위(빛 방향)를 보게
    pts={}
    for y in range(104):
        for x in range(104):
            px,py=x-a[0],y-a[1];u=px*ux+py*uy;v=px*nx+py*ny
            if -0.5<=u<=Ln+0.5 and abs(v)<=r: pts[x,y]=(u/Ln,v)
    for (x,y),(t,v) in pts.items():
        c=cols(t,v); p[x,y]=c; occupied.add((x,y))
def arms(hand,dy,Eo,drop=0):
    im=Image.new('RGBA',(104,104));p=im.load();occ=set()
    def upper(t,v): return A if v>0.5 else C if v<-0.5 else F
    def fore(t,v): return (L if v>0.5 else E) if t>0.7 else (A if v>0.5 else C if v<-0.5 else F)
    for sh,side in ((SH_L,1),(SH_R,-1)):     # 먼 팔(왼팔) 먼저 → 주손 팔이 위
        s=(sh[0],sh[1]+dy);e=(s[0]+side*Eo,(s[1]+hand[1])/2+drop)   # 앞으로 쥔 자세는 팔꿈치가 처짐
        limb(p,s,e,1.15,upper,occ);limb(p,e,hand,1.0,fore,occ)
    # 건틀릿: 두 손이 자루를 겹쳐 쥔 3×3, 금색 손등
    hx,hy=hand
    for x in range(hx-1,hx+2):
        for y in range(hy-1,hy+2): p[x,y]=E;occ.add((x,y))
    p[hx,hy-1]=L;p[hx-1,hy]=F
    # 바깥 외곽선 1px(검정)
    for x,y in list(occ):
        for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+a,y+b)
            if 0<=q[0]<104 and 0<=q[1]<104 and q not in occ and not p[q][3]: p[q]=H
    return im
def sword(hand,ang,Ls):
    im=Image.new('RGBA',(104,104));p=im.load()
    a=math.radians(ang);ax,ay=math.cos(a),-math.sin(a);nx,ny=ay,-ax
    gs=min(1,Ls/33)
    for y in range(104):
        for x in range(104):
            px,py=x-hand[0],y-hand[1];u=px*ax+py*ay;v=px*nx+py*ny
            if -4*gs<=u<-1.5 and abs(v)<=1.0: p[x,y]=E if abs(v)<0.6 else H   # 손 아래 자루 끝(손은 팔 레이어)
            elif 2<=u<4 and abs(v)<=3.4: p[x,y]=(L if v<=0 else B) if abs(v)<2.8 else H
            elif 4<=u<=Ls:
                hw=2.5*min(1,(Ls-u)/3+0.35)
                if abs(v)<=hw: p[x,y]=G if v>0.7 else D if v>-0.5 else I
    return im
def despeckle(im):
    p=im.load();out=im.copy();o=out.load()
    for y in range(104):
        for x in range(104):
            if p[x,y][3] and not any(0<=x+a<104 and 0<=y+b<104 and p[x+a,y+b][3] for a,b in ((1,0),(-1,0),(0,1),(0,-1))): o[x,y]=(0,0,0,0)
    return out
if __name__=='__main__':
    body0,cape0=body_base()
    L_={'cape':[],'sword_back':[],'body':[],'arms':[],'sword_front':[]}
    for k in range(1,11):
        hand,ang,Ls,dy,where=POSE[k];empty=Image.new('RGBA',(104,104))
        L_['cape'].append(despeckle(cape_pose(cape0,dy,CAPE_LAG[k],CAPE_FLARE[k])))
        L_['body'].append(despeckle(shift(body0,dy)))
        sw=sword(hand,ang,Ls)
        L_['sword_back'].append(sw if where=='back' else empty);L_['sword_front'].append(sw if where=='front' else empty)
        L_['arms'].append(arms(hand,dy,ELB[k],0 if where=='back' else 3))
    for n,fr in L_.items():
        os.makedirs(f'layers/{n}',exist_ok=True)
        for i,f in enumerate(fr): f.save(f'layers/{n}/{i+1:02d}.png')
