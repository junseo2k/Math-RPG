"""돌 파수꾼 내려찍기: 북·동·남 하체를 서쪽(왼다리 내딛는 런지)에 맞춤. 상체·검은 원본 유지."""
from PIL import Image
import numpy as np
from dump import frames
GRAY=(128,128,128)
def clean(f):
    f=f.copy(); m=(f[:,:,0]==128)&(f[:,:,1]==128)&(f[:,:,2]==128); f[m]=0; return f
def leg_from(tpl, top, bottom):
    """tpl: 8행(허벅지4+무릎·발4) 다리 조각 -> top~bottom 길이로 늘이거나 줄임"""
    L=bottom-top+1; low=tpl[4:]; th=tpl[:4]
    n=L-4
    if n<=0: return low[-L:]
    if n<=4: return np.concatenate([th[:n],low])
    return np.concatenate([th[:3]]+[th[2:3]]*(n-4)+[th[3:4],low])
def paste(dst,piece,top,x0):
    for dy in range(piece.shape[0]):
        for dx in range(piece.shape[1]):
            p=piece[dy,dx]
            if p[3]: dst[top+dy,x0+dx]=p
def frontback(sheet, lcols, rcols, dl, dr, xl, xr, keep_cols=()):
    F=[clean(f) for f in frames(sheet)]; T=F[0]
    tl=T[35:43,lcols[0]:lcols[1]+1]; tr=T[35:43,rcols[0]:rcols[1]+1]
    out=[]
    for i,f in enumerate(F):
        g=f.copy()
        # 다리 시작 행: 몸 가운데에 투명 틈이 생기는 첫 행
        s=next(y for y in range(30,44) if any(g[y,x,3]==0 for x in range(20,28)))
        keep=g.copy()
        g[s:,12:36]=0
        bl=42+dl[i]; br=42+dr[i]
        paste(g,leg_from(tl,s,bl),s,lcols[0]+xl[i])
        paste(g,leg_from(tr,s,br),s,rcols[0]+xr[i])
        for x in keep_cols:   # 다리 사이 검
            for y in range(s,48):
                if keep[y,x,3]: g[y,x]=keep[y,x]
        out.append(g)
    return out
def east():
    """11/25 사용자 결정: 동쪽 = 서쪽 9장 통째로 좌우 반전(원본 동쪽 6~9번은 몸 앞이 일직선으로 잘림)"""
    return [clean(f)[:,::-1].copy() for f in frames(4)]
def sheet(fr):
    s=np.zeros((144,144,4),np.uint8)
    for k,f in enumerate(fr): s[(k//3)*48:(k//3+1)*48,(k%3)*48:(k%3+1)*48]=f
    return s
if __name__=='__main__':
    pass
    # 남: 화면 오른쪽 = 왼다리(앞으로 = 아래), 북: 화면 왼쪽 = 왼다리(앞으로 = 위)
    S=frontback(3,(16,22),(25,31),
        dl=[0,0,0,0,0,-1,-1,-2,-2], dr=[0,0,-2,-1,2,3,3,3,3],
        xl=[0]*9, xr=[0,0,0,0,1,1,1,1,1], keep_cols=(23,24))
    N=frontback(1,(16,22),(25,31),
        dl=[0,0,-2,-2,-3,-3,-3,-3,-3], dr=[0,0,0,0,0,1,1,2,2],
        xl=[0,0,0,0,-1,-1,-1,-1,-1], xr=[0]*9)
    Eo=east(); Wo=[clean(f) for f in frames(4)]
    for name,fr in (('n',N),('e',Eo),('s',S),('w',Wo)):
        a=sheet(fr); Image.fromarray(a).save(f'sentinel_strike_{name}.png')
    # 비교: 위 원본·아래 수정, 4방향 x5
    rows=[]
    for d,fr in ((1,N),(2,Eo),(3,S),(4,Wo)):
        o=np.concatenate([clean(f) for f in frames(d)],1); n=np.concatenate(fr,1)
        rows+= [o,n,np.zeros((4,o.shape[1],4),np.uint8)]
    c=np.concatenate(rows,0); bg=np.full(c.shape,(236,236,236,255),np.uint8)
    im=Image.alpha_composite(Image.fromarray(bg),Image.fromarray(c))
    im.resize((im.width*4,im.height*4),Image.NEAREST).save('compare_x4.png')
