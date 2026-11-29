"""검 모양 맞추기: 몸(가장 큰 덩어리) 밖의 검 픽셀을 지우고, 같은 두께·색·길이의 곧은 검으로 다시 그림."""
from PIL import Image
import numpy as np
from collections import deque
BL=(169,183,200)   # 검날 밝은 면
SH=(124,144,172)   # 검날 그림자 면
FLASH={(169,183,200),(242,246,248)}
def sheetframes(p):
    n=np.array(Image.open(p)); return [n[(k//3)*48:(k//3+1)*48,(k%3)*48:(k%3+1)*48].copy() for k in range(9)]
def body_mask(f):
    op=(f[:,:,3]>0)&~np.array([[tuple(f[y,x,:3]) in FLASH for x in range(48)] for y in range(48)])
    seen=np.zeros((48,48),int); best=None; lab=0
    for y in range(48):
        for x in range(48):
            if op[y,x] and not seen[y,x]:
                lab+=1; q=deque([(y,x)]); seen[y,x]=lab; comp=[]
                while q:
                    cy,cx=q.popleft(); comp.append((cy,cx))
                    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        ny,nx=cy+dy,cx+dx
                        if 0<=ny<48 and 0<=nx<48 and op[ny,nx] and not seen[ny,nx]:
                            seen[ny,nx]=lab; q.append((ny,nx))
                if best is None or len(comp)>len(best): best=comp
    m=np.zeros((48,48),bool)
    for y,x in best: m[y,x]=True
    return m

L=17   # 검날 길이(손 쪽 끝 ~ 검끝), 서쪽 1~5번 실측 16~18의 중간
def line(p,q):
    (x0,y0),(x1,y1)=p,q; n=max(abs(x1-x0),abs(y1-y0))
    return [(round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n)) for i in range(n+1)]
def redraw(f):
    import itertools, math
    b=body_mask(f); sw=[(x,y) for y in range(48) for x in range(48) if f[y,x,3] and not b[y,x]]
    if len(sw)<6: return f
    cx,cy=np.argwhere(b).mean(0)[::-1]
    p,q=max(itertools.combinations(sw,2),key=lambda a:math.dist(*a))
    near,tip=sorted((p,q),key=lambda a:math.dist(a,(cx,cy)))
    d=math.dist(near,tip); ux,uy=(tip[0]-near[0])/d,(tip[1]-near[1])/d
    tip=(near[0]+ux*L,near[1]+uy*L)
    tip=(min(47,max(0,round(tip[0]))),min(47,max(0,round(tip[1]))))
    g=f.copy(); orig_blade=np.array([[tuple(f[y,x,:3])==BL and f[y,x,3]>0 for x in range(48)] for y in range(48)])
    for x,y in sw: g[y,x]=0
    pts=line(near,tip)
    off=(1,0) if abs(uy)>=abs(ux) else (0,1)   # 그림자 면: 세운 검은 오른쪽, 눕힌 검은 아래
    def put(x,y,c):
        if 0<=x<48 and 0<=y<48 and ((not b[y,x]) or orig_blade[y,x]): g[y,x]=(*c,255)
    for i,(x,y) in enumerate(pts):
        put(x,y,BL)
        if i<len(pts)-1: put(x+off[0],y+off[1],SH)
    return g
def sheet(fr):
    s=np.zeros((144,144,4),np.uint8)
    for k,f in enumerate(fr): s[(k//3)*48:(k//3+1)*48,(k%3)*48:(k%3+1)*48]=f
    return s
def run():
    from legs import east  # noqa: 원본 서쪽은 legs.py가 만든 시트
    W=sheetframes('sentinel_strike_w.png')
    # 서 7·8번: 머리 뒤에서 나오는 검 아래 어두운 줄(검 그림자 'o')이 몸으로 잡혀 두 줄로 보임 → 머리 오른쪽 밖은 지움
    for k,x0 in ((6,26),(7,27)):
        for y in range(12,17):
            for x in range(x0,48):
                if tuple(W[k][y,x,:3])==(91,111,138): W[k][y,x]=0
    W=[redraw(f) for f in W]
    S=sheetframes('sentinel_strike_s.png')
    # 남 4번: 몸 위로 그려진 검(35행 위)을 5번처럼 몸 뒤로 숨김(몸통은 5번과 같음)
    f4,f5=S[3],S[4]
    for y in range(35):
        for x in range(48):
            if f4[y,x,3] and tuple(f4[y,x,:3])==BL: f4[y,x]=f5[y,x]
    E=[f[:,::-1].copy() for f in W]
    return W,E,S

if __name__=='__main__':
    import runpy; runpy.run_path('legs.py',run_name='__main__')   # 하체 시트부터 새로 만든 뒤 검을 맞춤
    W,E,S=run()
    for name,fr in (('w',W),('e',E),('s',S)):
        Image.fromarray(sheet(fr)).save(f'sentinel_strike_{name}.png')
    sh=[np.array(Image.open(f'sentinel_strike_{d}.png')) for d in 'nesw']
    gif=[]
    for k in range(9):
        r,c=k//3,k%3
        row=np.concatenate([x[r*48:(r+1)*48,c*48:(c+1)*48] for x in sh],1)
        bg=Image.new('RGBA',(row.shape[1],48),(236,236,236,255))
        gif.append(Image.alpha_composite(bg,Image.fromarray(row)).convert('RGB').resize((row.shape[1]*4,192),Image.NEAREST))
    gif[0].save('strike_nesw_x4.gif',save_all=True,append_images=gif[1:],duration=[120]*8+[500],loop=0)
