"""11/25 키 포즈 S1·S3 팔 다시 그리기. v1(21_s_hit3_aseprite/layers)은 건드리지 않는다.
v1 팔 문제: 금색 철사(가늘고 김), S1 마름모로 몸 밖까지 벌어짐, S3 가슴 가로 막대.
v2: 팔 = 검은 판(E) + 빛 쪽 금 테두리(F) + 1px 검정 외곽선, 굵기 약 4px, 손 = idle 건틀릿 색.
S1 손은 머리 바로 위로 내림(팔 길이 맞추려고, 승인 손 위치 (52,47) → (51,54)), S3 손은 승인 위치 유지."""
import math,os,sys
sys.path.insert(0,'../21_s_hit3_aseprite')
os.chdir('../21_s_hit3_aseprite')
from PIL import Image
import build_final as BF
from build_layers import POSE,CAPE_LAG,CAPE_FLARE,shift,cape_pose
A,C,E,F,H,L=BF.A,BF.C,BF.E,BF.F,BF.H,BF.L
OUT='../22_s_hit3_pmm_trial/keypose_v2'
SH_R,SH_L=(43,69),(57,69)          # 화면 왼쪽 = 해부학적 오른어깨(주손)
# k: (손, 오른팔 팔꿈치, 왼팔 팔꿈치)
ARM={1:((51,54),(41,61),(61,61)),   # 높은 검: 위팔은 머리 옆으로 세우고, 아래팔이 머리 위에서 모임
     3:((50,73),(45,72),(55,72))}   # 타격: 두 팔이 어깨에서 손으로 모이는 V(팔꿈치 거의 폄)
def seg(p,occ,a,b,r):
    ax,ay=b[0]-a[0],b[1]-a[1];Ln=math.hypot(ax,ay) or 1;ux,uy=ax/Ln,ay/Ln;nx,ny=-uy,ux
    if nx-ny<0: nx,ny=-nx,-ny     # 법선을 오른쪽 위(광원 60°) 쪽으로
    for y in range(104):
        for x in range(104):
            px,py=x-a[0],y-a[1];u=px*ux+py*uy;v=px*nx+py*ny
            if -0.5<=u<=Ln+0.5 and abs(v)<=r:
                p[x,y]=F if v>r-1 else E;occ.add((x,y))
def arms(hand,er,el):
    im=Image.new('RGBA',(104,104));p=im.load();occ=set()
    for sh,e in ((SH_L,el),(SH_R,er)):   # 먼 팔(왼팔) 먼저 → 주손 팔이 위
        seg(p,occ,sh,e,1.6);seg(p,occ,e,hand,1.3)
    hx,hy=hand                            # 두 손이 같은 자루를 겹쳐 쥔 건틀릿
    for x in range(hx-2,hx+2):
        for y in range(hy-1,hy+2): p[x,y]=C;occ.add((x,y))
    for x in range(hx-2,hx+2): p[x,hy-1]=A
    p[hx+1,hy-1]=L
    for x,y in list(occ):
        for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+a,y+b)
            if 0<=q[0]<104 and 0<=q[1]<104 and q not in occ: p[q]=H
    return im
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    body0,cape0=BF.body_base()
    for k,(hand,er,el) in ARM.items():
        _,ang,Ls,dy,where=POSE[k]
        sw=BF.sword(hand,ang,Ls);c=Image.new('RGBA',(104,104))
        layers=[BF.despeckle(cape_pose(cape0,dy,CAPE_LAG[k],CAPE_FLARE[k]))]
        if where=='back': layers.append(sw)
        layers+= [BF.despeckle(shift(body0,dy)),arms(hand,er,el)]
        if where=='front': layers.append(sw)
        for l in layers: c.alpha_composite(l)
        c.save(f'{OUT}/s_{k:02d}_v2.png')
    # 비교: idle | S1 v1 | S1 v2 | S3 v1 | S3 v2 (x6, 파랑 = x52·y94)
    from PIL import ImageDraw
    srcs=[('idle',BF.BL.IDLE),('S1 v1','../22_s_hit3_pmm_trial/inputs/s_01.png'),('S1 v2',f'{OUT}/s_01_v2.png'),
          ('S3 v1','../22_s_hit3_pmm_trial/inputs/s_03.png'),('S3 v2',f'{OUT}/s_03_v2.png')]
    s=6;W=104*s;im=Image.new('RGBA',(W*5,W+20),(40,40,48,255));d=ImageDraw.Draw(im)
    for i,(n,pth) in enumerate(srcs):
        im.alpha_composite(Image.open(pth).convert('RGBA').resize((W,W),Image.NEAREST),(i*W,20))
        d.text((i*W+4,4),n,fill=(255,255,0,255))
        d.line([i*W+52*s,20,i*W+52*s,20+W],fill=(60,120,255,255));d.line([i*W,20+94*s,i*W+W,20+94*s],fill=(60,120,255,255))
    im.crop((0,0,W*5,20+100*s)).save('../22_s_hit3_pmm_trial/keypose_v2_compare_x6.png')
