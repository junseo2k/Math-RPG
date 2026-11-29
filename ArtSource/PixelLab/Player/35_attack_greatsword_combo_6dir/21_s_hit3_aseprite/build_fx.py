"""남쪽 3타 검격 효과: 실제 검날 축(손 위치·각도)을 프레임 사이로 보간해 검끝이 지나간 띠를 그린다.
S3 = 머리 위(S2)→가슴 앞(S3) 큰 호(검끝이 화면 왼쪽=주손 쪽으로 돌아 내려옴), S4 = S3→S4 짧은 잔상."""
import math,os
from PIL import Image
from build_layers import POSE
CREAM,CREAM_L,GRAY=(217,198,159),(253,230,189),(187,190,190)
def band(k0,k1,inner,outer,steps=240,a_edge=150,ccw=True,t_from=0.0,dy=0,fade=255):
    (h0,a0,L0,d0,_),(h1,a1,L1,d1,_)=POSE[k0],POSE[k1]
    if ccw and a1<a0: a1+=360
    im=Image.new('RGBA',(104,104));p=im.load()
    for i in range(steps+1):
        t=t_from+(1-t_from)*i/steps;hx=h0[0]+(h1[0]-h0[0])*t;hy=h0[1]+(h1[1]-h0[1])*t+dy
        a=math.radians(a0+(a1-a0)*t);L=L0+(L1-L0)*t;Lo=L*outer(t)
        w=t*(1-t)*4  # 가운데가 가장 두꺼운 초승달
        for r10 in range(int(L*inner*4),int(Lo*4)+1):
            r=r10/4;x=int(round(hx+math.cos(a)*r));y=int(round(hy-math.sin(a)*r))
            if not(0<=x<104 and 0<=y<104): continue
            f=(r-L*inner)/max(0.1,Lo-L*inner)
            if f<1-0.35*w: continue           # 바깥쪽 띠만 → 끝으로 갈수록 가늘어짐
            c=CREAM_L+(255,) if f>0.85 else CREAM+(230,) if f>0.6 else GRAY+(a_edge,)
            c=c[:3]+(min(c[3],fade),)
            if p[x,y][3]<c[3]: p[x,y]=c
    return im
if __name__=='__main__':
    os.makedirs('layers/fx',exist_ok=True)
    empty=Image.new('RGBA',(104,104))
    big=band(2,3,0.55,lambda t:1.35+0.15*math.sin(math.pi*t))   # 검끝보다 조금 바깥까지 → 크게
    # S4: 큰 호의 끝 25%만, 몸이 내려간 만큼(2px) 아래로, 옅게 = 짧은 잔상
    small=band(2,3,0.6,lambda t:1.3,t_from=0.72,dy=2,fade=170)
    for k in range(1,11): (big if k==3 else small if k==4 else empty).save(f'layers/fx/{k:02d}.png')
