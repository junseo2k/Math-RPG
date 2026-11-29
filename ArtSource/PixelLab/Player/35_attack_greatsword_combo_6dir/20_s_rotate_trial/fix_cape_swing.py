from PIL import Image
# 베는 쪽(화면 왼쪽)의 반대로 망토 밑단이 늦게 따라오며 오른쪽으로 휘날림
red=lambda R,G,B,A: A>0 and R>=30 and G<=0.45*R and B<=0.6*R
Y0=67
def make(SHEAR=0.3,STRETCH=0.03):
    body=Image.open('s_body.png').convert('RGBA');idle=Image.open('../04_ws_pmm/inputs/s_idle_104.png').convert('RGBA')
    b=body.load();i=idle.load();W,H=body.size
    for y in range(H):
        for x in range(W):
            if red(*b[x,y]) and (x>=58 or (x>=56 and y<66)): b[x,y]=(0,0,0,0)
    for y in range(75):
        for x in range(60,W):
            if b[x,y][3]: b[x,y]=(0,0,0,0)
    cape=Image.new('RGBA',(W,H));c=cape.load()
    CX=50
    # 역매핑: 줄마다 오른쪽으로 밀고(SHEAR) 오른쪽 절반만 넓힘(STRETCH) → 구멍 없음
    for Y in range(H):
        t=max(0,Y-Y0);sh=SHEAR*t;k=1+STRETCH*t
        for X in range(W):
            u=X-1-sh
            x=u if u<=CX else CX+(u-CX)/k
            xi=int(round(x))
            if 0<=xi<W and red(*i[xi,Y]): c[X,Y]=i[xi,Y]
    for y in range(H):
        for x in range(W):
            if c[x,y][3] and b[x,y][3]==0: b[x,y]=c[x,y]
    # 어깨와 휘날린 자락 사이 빈틈 메우기: 줄마다 몸 오른쪽 끝~자락 첫 픽셀을 망토 중간색으로
    im=body;p=b
    MID,DARK=(81,21,26,255),(35,11,11,255)
    rows=[]
    for y in range(64,90):
        rb=max([x for x in range(40,64) if p[x,y][3] and not red(*p[x,y])],default=None)
        cx=[x for x in range(rb+1 if rb else 56,W) if red(*p[x,y])] if rb else []
        rows.append((y,rb,cx[0] if cx else None))
    top=min([y for y,rb,c in rows if c is not None and rb is not None and c-rb>1],default=None)
    for y,rb,c in rows:
        if rb is None: continue
        if c is not None and c-rb>1:
            for x in range(rb+1,c): p[x,y]=MID
        elif top and 66<=y<top and c is None:
            w=1+(y-66)*3//max(1,top-66)   # 어깨에서 자락 쪽으로 점점 넓게
            for x in range(rb+1,rb+1+w): p[x,y]=DARK if x==rb+w else MID
    return im

if __name__=='__main__':
    make().save('s_body_cape_swing.png')
