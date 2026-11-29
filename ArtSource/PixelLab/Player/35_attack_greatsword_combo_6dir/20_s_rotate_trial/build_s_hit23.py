"""남쪽 2·3타: 막대기 동작표 흐름을 1타처럼 idle·f4 몸 + 다시 그린 칼로 합성."""
import os
from PIL import Image
from build_s_hit1 import strip_idle, strip_f4, dip, compose, PIVOT
import fix_cape_swing
H1='approved_s_hit1/frame_08.png'
# (칼 각도, 몸, dy, dx, 망토 휘날림, 손 위치 보정 px,py)
# 칼은 손에 꽉 쥔 채 한 방향으로만 돈다(뒤집히거나 반대쪽으로 튀지 않게). 판정 프레임만 크게 이동.
# 세운 칼은 손(55,71)에서 80~85°로 → 머리 오른쪽을 지남
HIT2={2:(235,'f4',2,0,0.34,(0,0)),         # 칼끝을 바닥 쪽으로 낮게 내림(웅크림)
      3:(125,'f4',-1,0,0.38,(0,-1)),       # 판정: 아래→위로 크게 베어 올림 110°, 윗몸 일어남
      4:(100,'f4',-1,0,0.3,(0,-1)),        # 계속 올라감
      5:(88,'idle',-1,0,None,(2,-1)),      # 세움
      6:(84,'idle',0,0,None,(2,-1)),
      7:(82,'idle',-1,0,None,(2,-1)),
      8:(82,'idle',-1,0,None,(2,-1))}
HIT3={2:(214,'f4',3,0,0.38,(0,0)),         # 판정: 왼쪽 아래로 내려치기
      3:(210,'f4',3,0,0.34,(0,1)),
      4:(206,'f4',2,0,0.28,(0,1)),
      5:(178,'f4',2,0,0.2,(0,0)),          # 낮은 칼을 왼쪽으로 들어 올림
      6:(142,'f4',1,0,0.12,(0,0)),
      7:(108,'f4',1,0,0.06,(0,-1)),
      8:(80,'idle',0,0,None,(2,-1)),       # 다시 세움
      9:(62,'idle',0,0,None,(1,-1)),       # idle 45°로 눕힘
      10:None}
def build(table,first,n):
    fr={1:first}
    for k in range(2,n+1):
        t=table[k]
        if t is None: fr[k]=Image.open('../04_ws_pmm/inputs/s_idle_104.png').convert('RGBA');continue
        ang,b,dy,dx,sh,(ox,oy)=t
        body=strip_idle() if b=='idle' else strip_f4(fix_cape_swing.make(sh))
        px,py=PIVOT[b]
        fr[k]=compose(dip(body,dy,dx),ang,(px+dx+ox,py+dy+oy))
    return fr
def save(fr,out,name):
    os.makedirs(out,exist_ok=True);n=len(fr)
    for k in fr: fr[k].save(f'{out}/frame_{k:02d}.png')
    sh=Image.new('RGBA',(104*n,104))
    for k in fr: sh.alpha_composite(fr[k],((k-1)*104,0))
    sh.save(f'{out}/{name}_{n}f.png')
    st=Image.new('RGBA',(312*n,312),(40,40,48,255))
    for k in fr: st.alpha_composite(fr[k].resize((312,312),Image.NEAREST),((k-1)*312,0))
    st.save(f'{out}/{name}_strip_x3.png')
def gif(frames,path,ms):
    def bg(im):
        o=Image.new('RGBA',(416,416),(40,40,48,255));o.alpha_composite(im.resize((416,416),Image.NEAREST));return o.convert('P',palette=Image.ADAPTIVE)
    g=[bg(f) for f in frames];g[0].save(path,save_all=True,append_images=g[1:],duration=ms,loop=0)
if __name__=='__main__':
    h2=build(HIT2,Image.open(H1).convert('RGBA'),8);save(h2,'s_hit2_v3','s_hit2')
    h3=build(HIT3,h2[8],10);save(h3,'s_hit3_v3','s_hit3')
    h1=[Image.open(f'approved_s_hit1/frame_{k:02d}.png').convert('RGBA') for k in range(1,9)]
    # 이어 재생: 2타 f1·3타 f1·3타 f10 빼기(23장)
    chain=h1+[h2[k] for k in range(2,9)]+[h3[k] for k in range(2,10)]
    gif(chain,'s_combo_chain_v3_16fps_x4.gif',62);gif(chain,'s_combo_chain_v3_6fps_x4.gif',166)
