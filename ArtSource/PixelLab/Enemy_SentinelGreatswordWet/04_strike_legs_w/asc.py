import sys
from PIL import Image
import numpy as np
from dump import frames
M={(48,59,82):'#',(67,83,109):'%',(91,111,138):'o',(124,144,172):'+',(169,183,200):'|',(210,217,223):'w',(242,246,248):'W',(89,75,64):'b',(128,128,128):'.'}
def ch(p):
    if p[3]==0: return '.'
    t=tuple(int(x) for x in p[:3]); return M.get(t,'?')
if __name__=='__main__':
 d=int(sys.argv[1]); fr=[int(x) for x in sys.argv[2].split(',')]; y0,y1=int(sys.argv[3]),int(sys.argv[4]); x0,x1=int(sys.argv[5]),int(sys.argv[6])
 F=frames(d)
 for y in range(y0,y1):
     print(f'{y:2d} '+'   '.join(''.join(ch(F[f-1][y,x]) for x in range(x0,x1)) for f in fr))
