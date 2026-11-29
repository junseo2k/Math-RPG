# 서쪽 쓰러짐을 부서지게: 원본 프레임 + 돌 조각(f2~) + 금(f4) + 덩어리 붕괴(f5~f7). 색은 원본 팔레트만.
import numpy as np
from PIL import Image
rng=np.random.default_rng(7)
G=43  # 발 기준선
DARK=(48,59,82,255); MID=(67,83,109,255); LITE=(124,144,172,255); M2=(91,111,138,255)
g=Image.open('death_w_before.gif'); fr=[]
for k in range(g.n_frames):
    g.seek(k); fr.append(np.array(g.convert('RGBA')))
def chunks(a,n=7):
    ys,xs=np.nonzero(a[:,:,3]); pts=np.c_[xs,ys]
    seeds=pts[rng.choice(len(pts),n,replace=False)]
    lab=np.argmin(((pts[:,None,:]-seeds[None])**2).sum(2),1)
    return pts,lab
def helmet(a):
    ys=np.nonzero(a[:,:,3])[0]; top=ys.min()
    m=np.zeros(a.shape[:2],bool); m[top:top+9,18:30]=True
    return m & (a[:,:,3]>0)
def collapse(a,k,spread,gap,src=None):
    src=a if src is None else src
    hm=helmet(src); body=a.copy(); body[hm]=0
    pts,lab=chunks(body)
    out=np.zeros_like(a); cx=pts[:,0].mean()
    order=sorted(set(lab),key=lambda c:-pts[lab==c,1].mean())
    for c in order[::-1]:
        p=pts[lab==c]; my=p[:,1].mean(); mx=p[:,0].mean()
        ny=G-(G-my)*k; nx=cx+(mx-cx)*(1+spread)
        dy=int(round(ny-my)); dx=int(round(nx-mx))+int(rng.integers(-1,2))
        for x,y in p:
            X,Y=x+dx,min(y+dy,G)
            if 0<=X<48 and 0<=Y<48: out[Y,X]=a[y,x]
    # 투구는 한 덩어리로: 가운데가 같은 비율로 내려앉고 좌우 그대로, 무더기 위에 그림
    hy,hx=np.nonzero(hm); my=hy.mean(); dy=int(round((G-(G-my)*k)-my))
    dy=min(dy,G-hy.max())
    for y,x in zip(hy,hx):
        if 0<=y+dy<48: out[y+dy,x]=src[y,x]
    # 덩어리 경계에 틈
    if gap:
        for c in set(lab):
            p=pts[lab==c]
            edge=p[rng.random(len(p))<gap]
    return out
def crack(a,lines):
    a=a.copy()
    for (x0,y0,x1,y1) in lines:
        n=max(abs(x1-x0),abs(y1-y0))+1
        for t in np.linspace(0,1,n):
            x=int(round(x0+(x1-x0)*t)); y=int(round(y0+(y1-y0)*t))
            if a[y,x,3]: a[y,x]=(0,0,0,0)
    return a
def chip(a,x,y,big):
    pat=[(0,0,LITE),(1,0,LITE),(2,0,MID),(0,1,MID),(1,1,DARK),(2,1,DARK)] if big else [(0,0,MID),(1,0,DARK),(0,1,DARK)]
    for dx,dy,c in pat:
        X,Y=int(x)+dx,int(y)+dy
        if 0<=X<48 and 0<=Y<48: a[Y,X]=c
# 조각 궤적: 시작 프레임, 시작점, 속도
chips=[(1,34,18,1.4,-2.4,1),(1,33,26,2.0,-1.4,0),(2,35,22,1.2,-2.8,1),(3,33,20,2.0,-2.0,0),(3,35,28,2.4,-1.2,1),(4,32,24,1.4,-2.4,0),(4,34,32,2.2,-1.6,1)]
out=[]
for k,a in enumerate(fr):
    b=a.copy()
    if k==3:
        hm=helmet(a); b=crack(b,[(14,24,22,30),(20,33,28,27)]); b[hm]=a[hm]
    if k==4: b=collapse(crack(a,[(14,26,22,32),(20,35,29,29),(25,24,31,30)]),0.85,0.10,0,src=a)
    if k==5: b=collapse(a,0.55,0.30,0)
    if k==6: b=collapse(a,0.32,0.45,0)
    for (s,x,y,vx,vy,big) in chips:
        t=k-s
        if t>=0:
            X=x+vx*t; Y=y+vy*t+0.55*t*t
            if Y<G: chip(b,X,Y,big)
            else: chip(b,X,G,0)
    if k>=5:  # 바닥 부스러기
        for _ in range(6+3*(k-5)):
            X=int(rng.integers(4,44)); 
            if b[G,X,3]==0: b[G,X]=M2
    out.append(b)
ims=[Image.fromarray(o) for o in out]
sheet=Image.new('RGBA',(48*len(ims),48)); [sheet.paste(im,(i*48,0)) for i,im in enumerate(ims)]
sheet.save('death_w_crumble_sheet.png')
for i,im in enumerate(ims): im.save(f'death_w_f{i+1}.png')
# 미리보기: 위 원본·가운데 새 서쪽·아래 동쪽 참고, 6배, 100ms
S=6; e=Image.open('ref_death_e.gif'); ef=[]
for k in range(e.n_frames): e.seek(k); ef.append(e.convert('RGBA').copy())
frames=[]
for i in range(7):
    c=Image.new('RGBA',(48*S*3+16,48*S),(58,58,68,255))
    for j,im in enumerate([Image.fromarray(fr[i]),ims[i],ef[i]]):
        c.alpha_composite(im.resize((48*S,48*S),Image.NEAREST),(j*(48*S+8),0))
    frames.append(c.convert('P',palette=Image.ADAPTIVE))
frames[0].save('compare_before_after_eref_x6.gif',save_all=True,append_images=frames[1:],duration=100,loop=0)
strip=Image.new('RGBA',(7*48*5,2*48*5),(58,58,68,255))
for i in range(7):
    strip.alpha_composite(Image.fromarray(fr[i]).resize((240,240),Image.NEAREST),(i*240,0))
    strip.alpha_composite(ims[i].resize((240,240),Image.NEAREST),(i*240,240))
strip.save('compare_before_after_strip_x5.png')
gif=[im.convert('RGBA') for im in ims]
bgf=[]
for im in gif:
    bgf.append(im)
ims[0].save('death_w_crumble.gif',save_all=True,append_images=ims[1:],duration=100,loop=0,disposal=2,transparency=0)
