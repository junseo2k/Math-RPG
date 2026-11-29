"""남 핵심 자세 3·5·7번: PixelLab 회전본(실제 정면 = 결과의 se칸)을 48칸·원본 남쪽 색으로 맞춤. 5번은 옆으로 뻗은 검을 앞(보는 쪽)으로 짧게."""
from PIL import Image
import numpy as np
PAL=[(48,59,82),(67,83,109),(91,111,138),(124,144,172),(169,183,200),(136,156,182),(210,217,223),(57,71,94),(106,126,154),(80,99,125),(154,170,191)]
P=np.array(PAL)
def snap(a):
    o=a.copy()
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if a[y,x,3]:
                c=P[np.argmin(((P-a[y,x,:3].astype(int))**2).sum(1))]; o[y,x]=(*c,255)
            else: o[y,x]=0
    return o
BL,SH=(169,183,200),(124,144,172)
def key(k):
    a=np.array(Image.open(f'rot/out/f{k}/7_se.png').convert('RGBA'))
    a[:,:,3]=np.where(a[:,:,3]>127,255,0)
    if k==5:
        # 오른쪽으로 뻗은 검(손 바깥 x>=41, 39~45행) 지우고, 손 아래로 앞을 향해 짧아진 검(2px×4)을 그림
        a[39:46,41:]=0
        for y in range(42,46):
            a[y,38]=(*BL,255)
            if y<45: a[y,39]=(*SH,255)
    return snap(a)[8:56,8:56]
if __name__=='__main__':
    for k in (3,5,7): Image.fromarray(key(k)).save(f'key/s_f{k}.png')
