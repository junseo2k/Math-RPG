"""11/25 PixelLab 남쪽 3연격(64px 29장, 130ms) 원본에 태양 메달 추가. 원본은 orig/에 그대로.
사용자 결정: 남쪽은 옆모습 렌즈(v5와 같음), 몸이 옆으로 돈 f8~f14만 원형(서쪽과 같은 구슬 21px + 8방향 빛줄기).
위치 = 해부학적 왼어깨(화면 오른쪽), 망토가 어깨에 붙는 곳. f8~f14는 원본 가슴의 둥근 판(5b5541) 가운데.
가림: 검날(회색 3색)·검격 흰색·크림, 그리고 프레임별로 앞에 오는 손·팔 상자(HIDE)는 원본 픽셀을 메달 위에 다시 둠."""
import json
from PIL import Image,ImageDraw
import numpy as np
J,A_,C_,B_,L_=(253,230,189),(252,219,109),(174,120,58),(145,81,27),(210,168,85)
LENS={(0,-2):C_,(0,-1):A_,(0,0):J,(0,1):A_,(0,2):C_,(1,-1):B_,(1,0):C_,(1,1):B_,(0,-3):L_,(0,-4):C_,(0,3):L_,(0,4):C_,(2,0):L_,(3,0):C_}
ROUND={(0,0):J}
for dx in (-1,0,1):
    for dy in (-1,0,1):
        if (dx,dy)!=(0,0): ROUND[dx,dy]=A_
for d in (-2,2): ROUND[0,d]=C_;ROUND[d,0]=C_
for a in (-1,1):
    for b in (-2,2): ROUND[a,b]=B_;ROUND[b,a]=B_
for i,c in zip((3,4,5),(L_,C_,B_)):
    for ux,uy in ((0,-1),(0,1),(-1,0),(1,0)): ROUND[ux*i,uy*i]=c
for i,c in zip((2,3),(L_,C_)):
    for ux in (-1,1):
        for uy in (-1,1): ROUND[ux*i,uy*i]=c
# 프레임: (모양, 중심) — 렌즈는 어깨 바깥 옆면, 원형은 가슴 둥근 판 가운데
POS={1:('L',(35,27)),2:('L',(35,27)),3:('L',(35,27)),4:('L',(36,27)),5:('L',(37,28)),6:('L',(38,29)),7:('L',(35,29)),
     8:('R',(28,32)),9:('R',(28,32)),10:('R',(28,32)),11:('R',(28,32)),12:('R',(28,32)),13:('R',(30,31)),14:('R',(33,30)),
     15:('L',(34,26)),16:('L',(34,25)),17:('L',(34,25)),18:('L',(34,25)),19:('L',(34,25)),20:('L',(34,26)),
     21:('L',(36,31)),22:('L',(38,31)),23:('L',(38,31)),24:('L',(38,31)),25:('L',(37,30)),26:('L',(36,29)),
     27:('L',(35,28)),28:('L',(35,27)),29:('L',(35,27))}
HIDE={f:[(0,0,63,63)] for f in (1,2,3,4,28,29,15,16,17,18,19,20)}   # 손·자루가 왼어깨 앞(f1~4·28·29), 들어 올린 팔이 어깨 앞(f15~20, 11/25 사용자 '팔 뒤로 숨기기'): 메달 전부 가림
OCC={(192,194,192),(107,115,107),(165,168,167),(252,252,251)}
def run():
    src=Image.open('orig/s_combo_pixellab_29f.gif');dur=[];out=[];rep=[]
    for i in range(src.n_frames):
        src.seek(i);dur.append(src.info.get('duration'))
        f=i+1;o=np.array(src.convert('RGBA'));n=o.copy()
        shape,(cx,cy)=POS[f];S=LENS if shape=='L' else ROUND
        hidden=0;drawn=[]
        for (dx,dy),c in S.items():
            x,y=cx+dx,cy+dy
            if not(0<=x<64 and 0<=y<64): continue
            v=o[y,x]
            if f in HIDE and HIDE[f]==[(0,0,63,63)]: hidden+=1;continue
            if v[3] and (tuple(v[:3]) in OCC or any(x0<=x<=x1 and y0<=y<=y1 for x0,y0,x1,y1 in HIDE.get(f,[]))): hidden+=1;continue
            n[y,x]=(*c,255);drawn.append((x,y))
        out.append(n);rep.append({'frame':f,'shape':shape,'center':[cx,cy],'drawn':len(drawn),'hidden_by_blade_or_arm':hidden})
    return src,dur,out,rep
if __name__=='__main__':
    import os;os.makedirs('medal/frames',exist_ok=True)
    src,dur,out,rep=run()
    for i,n in enumerate(out): Image.fromarray(n).save(f'medal/frames/f{i+1:02d}.png')
    ims=[Image.fromarray(n) for n in out]
    # GIF: 원본과 같은 투명 GIF(장당 시간 그대로)
    def to_p(im):
        rgb=Image.new('RGB',im.size,(0,0,0));rgb.paste(im,mask=im.split()[3])
        p=rgb.quantize(colors=255);pal=p.getpalette();a=np.array(im)[:,:,3]
        arr=np.array(p);arr[a==0]=255;q=Image.fromarray(arr.astype('uint8'),'P');pal=pal[:765]+[0,0,0];q.putpalette(pal);return q
    ps=[to_p(m) for m in ims]
    ps[0].save('medal/s_combo_pixellab_29f_medal.gif',save_all=True,append_images=ps[1:],duration=dur,loop=0,transparency=255,disposal=2)
    json.dump(rep,open('medal/report.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    for r in rep: print(r)
