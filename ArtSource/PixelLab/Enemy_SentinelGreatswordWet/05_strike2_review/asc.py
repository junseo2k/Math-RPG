import sys
from PIL import Image
import numpy as np
from build import load
M={(48,59,82):'#',(67,83,109):'%',(91,111,138):'o',(124,144,172):'+',(169,183,200):'|',(210,217,223):'w',(136,156,182):'/',(89,75,64):'b'}
def ch(p):
    if p[3]==0: return '.'
    return M.get(tuple(int(v) for v in p[:3]),'?')
if __name__=='__main__':
    d=sys.argv[1]; fr=[int(x) for x in sys.argv[2].split(',')]; y0,y1,x0,x1=map(int,sys.argv[3:7])
    F=load(d)
    for y in range(y0,y1): print(f'{y:2d} '+'  '.join(''.join(ch(F[f-1][y,x]) for x in range(x0,x1)) for f in fr))
