from PIL import Image
# ponytail: 날리는 망토 = x>=58 빨강, idle 망토를 머리 중심 맞춰 몸 뒤에만 붙임
red=lambda R,G,B,A: A>0 and R>=30 and G<=0.45*R and B<=0.6*R
body=Image.open('s_body.png').convert('RGBA');idle=Image.open('../04_ws_pmm/inputs/s_idle_104.png').convert('RGBA')
b=body.load();i=idle.load();W,H=body.size
for y in range(H):
    for x in range(W):
        if red(*b[x,y]) and (x>=58 or (x>=56 and y<66)): b[x,y]=(0,0,0,0)
DX,DY=1,0
for y in range(H):
    for x in range(W):
        if red(*i[x,y]):
            X,Y=x+DX,y+DY
            if 0<=X<W and 0<=Y<H and b[X,Y][3]==0: b[X,Y]=i[x,y]
body.save('s_body_cape.png')
