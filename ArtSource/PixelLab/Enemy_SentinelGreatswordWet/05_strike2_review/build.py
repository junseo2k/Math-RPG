"""돌 파수꾼 공격 2차 시트: 동쪽 기준. 서쪽 = 동쪽 9장 통째 좌우 반전(11/25 사용자 결정). 첫 칸 회색 선택 배경은 투명으로."""
from PIL import Image
import numpy as np
SRC={'s':'src/5_s.png','w':'src/6_w.png','e':'src/7_e.png','n':'src/8_n.png'}
def load(d):
    a=np.array(Image.open(SRC[d]).convert('RGBA'))
    a[(a[:,:,0]==128)&(a[:,:,1]==128)&(a[:,:,2]==128)]=0
    return [a[r*48:(r+1)*48,c*48:(c+1)*48].copy() for r in range(3) for c in range(3)]
def sheet(fr):
    s=np.zeros((144,144,4),np.uint8)
    for k,f in enumerate(fr): s[(k//3)*48:(k//3+1)*48,(k%3)*48:(k%3+1)*48]=f
    return s
if __name__=='__main__':
    F={d:load(d) for d in 'nesw'}
    F['w']=[f[:,::-1].copy() for f in F['e']]
    for d,fr in F.items(): Image.fromarray(sheet(fr)).save(f'sentinel_strike2_{d}.png')
    rows=[np.concatenate(F[d],1) for d in 'ewsn']
    c=np.concatenate(rows,0); bg=Image.new('RGBA',(c.shape[1],c.shape[0]),(236,236,236,255))
    Image.alpha_composite(bg,Image.fromarray(c)).resize((c.shape[1]*4,c.shape[0]*4),Image.NEAREST).save('compare_after_x4.png')
