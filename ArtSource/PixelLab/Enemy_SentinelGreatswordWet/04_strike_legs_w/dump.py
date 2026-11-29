import sys
from PIL import Image
import numpy as np
names={1:'n',2:'e',3:'s',4:'w'}
def frames(i):
    a=np.array(Image.open('src/'+{1:'1_n',2:'2_e',3:'3_s',4:'4_w'}[i]+'.png').convert('RGBA'))
    return [a[r*48:(r+1)*48,c*48:(c+1)*48] for r in range(3) for c in range(3)]
