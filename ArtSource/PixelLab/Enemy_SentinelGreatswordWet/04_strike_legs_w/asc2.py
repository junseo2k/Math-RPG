import sys
from PIL import Image
import numpy as np
from asc import ch
from dump import frames
from legs import clean
def sheetframes(p):
    n=np.array(Image.open(p)); return [n[(k//3)*48:(k//3+1)*48,(k%3)*48:(k%3+1)*48] for k in range(9)]
fr=[int(x) for x in sys.argv[2].split(',')]
A=sheetframes(sys.argv[1]); y0,y1,x0,x1=map(int,sys.argv[3:7])
for y in range(y0,y1): print(f'{y:2d} '+'   '.join(''.join(ch(A[f-1][y,x]) for x in range(x0,x1)) for f in fr))
