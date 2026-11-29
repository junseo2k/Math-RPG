"""layers/*.png 10장을 레이어가 나뉜 .aseprite로 직접 쓴다(Aseprite 파일 형식 문서 기준, RGBA)."""
import struct,zlib,sys
from PIL import Image
LAYERS=[('cape','cape'),('sword_behind_head','sword_back'),('body','body'),('arms_hands','arms'),('slash_fx','fx'),('sword','sword_front')]  # 아래→위
N=10;W=H=104;DUR=62
TAGS=[(0,1,'raise'),(2,2,'hit'),(3,6,'low_finish'),(7,9,'recover')]
def s(t): b=t.encode('utf-8');return struct.pack('<H',len(b))+b
def chunk(t,d): return struct.pack('<IH',len(d)+6,t)+d
def build(out):
    frames=[]
    for f in range(N):
        ch=[]
        if f==0:
            for name,_ in LAYERS:
                ch.append(chunk(0x2004,struct.pack('<HHHHHHB3x',3,0,0,0,0,0,255)+s(name)))
            t=struct.pack('<H8x',len(TAGS))
            for a,b,n in TAGS: t+=struct.pack('<HHBH6x3Bx',a,b,0,1,200,120,60)+s(n)
            ch.append(chunk(0x2018,t))
        for li,(_,d) in enumerate(LAYERS):
            im=Image.open(f'layers/{d}/{f+1:02d}.png').convert('RGBA');bb=im.getbbox()
            if not bb: continue
            c=im.crop(bb)
            data=struct.pack('<HhhBHh5x',li,bb[0],bb[1],255,2,0)+struct.pack('<HH',*c.size)+zlib.compress(c.tobytes())
            ch.append(chunk(0x2005,data))
        body=b''.join(ch)
        frames.append(struct.pack('<IHHH2xI',16+len(body),0xF1FA,min(len(ch),0xFFFF),DUR,len(ch))+body)
    fb=b''.join(frames)
    hdr=struct.pack('<IHHHHHIHII B3x H BB hhHH',128+len(fb),0xA5E0,N,W,H,32,1,100,0,0,0,0,1,1,0,0,16,16)
    hdr+=b'\0'*(128-len(hdr))
    open(out,'wb').write(hdr+fb)
if __name__=='__main__': build(sys.argv[1])
