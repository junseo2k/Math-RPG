"""남·북 9장 조립(동쪽 박자: 2~4 딛기, 5 타격, 6 유지, 7~9 반대 다리로 딛기).
남: 1 = 원본, 3·5·7 = 승인 핵심 자세, 사이 = 핵심 자세의 검 길이만 바꿈(앞으로 기울수록 짧아 보임).
북: 1 = 원본, 나머지 = key_n 방식(원본 3번 몸통을 동쪽 머리 높이만큼 내림 + 다리)."""
from PIL import Image
import numpy as np
from build import load, sheet
import key_s, key_n
SH=(124,144,172,255); BL=(169,183,200,255)
def s_frames():
    S0=load('s')[0]; k3,k5,k7=(np.array(Image.open(f'key/s_f{k}.png')) for k in (3,5,7))
    f2=k3.copy()
    for x,y in ((32,7),(33,6),(33,5)): f2[y,x]=SH          # 더 세운 검 = 더 길어 보임
    f4=k3.copy(); f4[:12,28:34]=0                          # 앞으로 기울어 짧아짐
    f9=k3.copy(); f9[:10,28:34]=0
    f6=k5.copy(); f6[38,30]=BL; f6[38,31]=SH; f6[39,30]=BL  # 검끝이 더 아래로
    return [S0,f2,k3,f4,k5,f6,k7,k7.copy(),f9]
def n_frames():
    N=load('n')
    def make(drop,legs):
        g=np.zeros((48,48,4),np.uint8); g[drop:35+drop]=N[2][:35]
        lg=legs[drop:]; m=lg[:,:,3]>0; sub=g[35+drop:43]; sub[m]=lg[m]; return g
    step=N[2][35:43]; together=N[0][35:43]; other=step[:,::-1]
    # 동쪽 머리 y: 6,7,9,9,9,9,10,10,9 → 북 원본 3번(머리 7) 기준 내림 0,2,2,2,2,3,3,2
    plan=[(0,step),(2,step),(2,step),(2,together),(2,together),(3,other),(3,other),(2,other)]
    return [N[0]]+[make(d,l) for d,l in plan]
if __name__=='__main__':
    S=s_frames(); Nn=n_frames()
    Image.fromarray(sheet(S)).save('sentinel_strike2_s.png'); Image.fromarray(sheet(Nn)).save('sentinel_strike2_n.png')
    from build import load as L
    E=[np.array(Image.open('sentinel_strike2_e.png'))[(k//3)*48:(k//3+1)*48,(k%3)*48:(k%3+1)*48] for k in range(9)]
    W=[f[:,::-1] for f in E]
    rows=[np.concatenate(x,1) for x in (E,W,S,Nn)]
    c=np.concatenate(rows,0); bg=Image.new('RGBA',(c.shape[1],c.shape[0]),(236,236,236,255))
    Image.alpha_composite(bg,Image.fromarray(c)).resize((c.shape[1]*4,c.shape[0]*4),Image.NEAREST).save('compare_all9_x4.png')
    gif=[]
    for k in range(9):
        row=np.concatenate([N_[k] for N_ in (Nn,E,S,W)],1)
        bg=Image.new('RGBA',(row.shape[1],48),(236,236,236,255))
        gif.append(Image.alpha_composite(bg,Image.fromarray(row)).convert('RGB').resize((row.shape[1]*4,192),Image.NEAREST))
    gif[0].save('strike2_nesw_x4.gif',save_all=True,append_images=gif[1:],duration=[100]*8+[400],loop=0)
