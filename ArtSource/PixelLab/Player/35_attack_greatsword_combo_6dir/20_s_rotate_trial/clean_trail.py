import sys
from PIL import Image
# ponytail: 칼날 띠는 손으로 잡은 직선, 프레임마다 좌표를 넘김
def clean(src,dst,a,b,r=3.0):
    im=Image.open(src).convert('RGBA');p=im.load();W,H=im.size
    (x1,y1),(x2,y2)=a,b;dx,dy=x2-x1,y2-y1;L2=dx*dx+dy*dy
    n=0
    for y in range(H):
        for x in range(W):
            R,G,B,A=p[x,y]
            if A==0: continue
            if max(R,G,B)-min(R,G,B)<50 and (R+G+B)/3>100:
                t=max(0,min(1,((x-x1)*dx+(y-y1)*dy)/L2))
                d=((x-x1-t*dx)**2+(y-y1-t*dy)**2)**.5
                if d>r: p[x,y]=(0,0,0,0);n+=1
    im.save(dst);return n
if __name__=='__main__':
    print(clean('t0.png','s_body.png',(5,56.5),(36,69.5)))
