"""북 핵심 자세 3·5·7번 직접 구성: 몸통 = 원본 북 3번(팔을 옆에 붙임), 동쪽 머리 높이만큼 내림.
다리: 3번 = 원본 3번 딛기, 5번 = 원본 1번 모은 다리, 7번 = 3번 다리 좌우 반전(반대 다리로 딛기)."""
from PIL import Image
import numpy as np
from build import load
N=load('n')
DROP={3:2,5:2,7:3}   # 동쪽 머리 y 6→9·9·10, 북 원본 3번 머리 y7 기준
def key(k):
    tor=N[2][:35]; legs={3:N[2][35:43],5:N[0][35:43],7:N[2][35:43][:,::-1]}[k]
    d=DROP[k]; g=np.zeros((48,48,4),np.uint8)
    g[d:35+d]=tor
    lg=legs[d:]
    m=lg[:,:,3]>0; sub=g[35+d:43]; sub[m]=lg[m]
    return g
if __name__=='__main__':
    for k in (3,5,7): Image.fromarray(key(k)).save(f'key/n_f{k}.png')
