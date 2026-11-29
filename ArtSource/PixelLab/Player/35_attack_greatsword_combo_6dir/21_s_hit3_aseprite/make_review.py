"""layers/ 로 번호 포즈 시트·동쪽 비교 GIF·게임용 시트(104×10) 만들기. 인자: 이름 접두사."""
import sys
from PIL import Image,ImageDraw,ImageFont,ImageSequence
P=sys.argv[1]
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',22);FB=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',24)
BG=(40,40,48,255);ORDER=('cape','sword_back','body','arms','fx','sword_front')
comp=[]
for k in range(1,11):
    c=Image.new('RGBA',(104,104))
    for n in ORDER: c.alpha_composite(Image.open(f'layers/{n}/{k:02d}.png'))
    comp.append(c)
sheet=Image.new('RGBA',(1040,104))
for i,c in enumerate(comp): sheet.alpha_composite(c,(i*104,0)); c.save(f'{P}_frame_{i+1:02d}.png')
sheet.save(f'{P}_10f.png')
idle=Image.open('../04_ws_pmm/inputs/s_idle_104.png').convert('RGBA')
h2=Image.open('../20_s_rotate_trial/s_hit2_v3/frame_08.png').convert('RGBA')
NAME={1:'준비',2:'준비',3:'타격',4:'낮은 마무리',5:'낮은 마무리',6:'낮은 마무리',7:'낮은 마무리',8:'복귀',9:'복귀',10:'복귀'}
s=3;cw=104*s
sh=Image.new('RGBA',(cw*10,cw+60),BG);d=ImageDraw.Draw(sh)
for i,c in enumerate(comp):
    sh.alpha_composite(c.resize((cw,cw),Image.NEAREST),(i*cw,60))
    col=(255,120,120) if i==2 else (230,230,230)
    d.text((i*cw+10,6),f'S{i+1}',font=FB,fill=col);d.text((i*cw+70,8),NAME[i+1],font=F,fill=col)
sh.save(f'{P}_poses_numbered.png')
E=[f.convert('RGBA') for f in ImageSequence.Iterator(Image.open('C:/Users/이준서/Desktop/모션/combo_chain_east_16fps_x4.gif'))]
EMAP=[13,14,15,16,17,18,20,21,22,23]
seq=[('pre',E[12],h2,'2타 끝 (임시, 3타 아님)','#13')]
seq+=[('hit3',E[e],comp[i],f'3타 S{i+1} {NAME[i+1]}',f'#{e+1}') for i,e in enumerate(EMAP)]
seq+=[('post',E[23],idle,'idle 정지 (검토용, 3타 아님)','#24')]*2
W=416;fr=[]
for kind,e,sm,lab,el in seq:
    o=Image.new('RGBA',(W*2,W+56),BG);d=ImageDraw.Draw(o)
    o.alpha_composite(e.resize((W,W),Image.NEAREST),(0,56));o.alpha_composite(sm.resize((W,W),Image.NEAREST),(W,56))
    col=(255,200,90) if kind!='hit3' else ((255,120,120) if 'S3' in lab else (230,230,230))
    d.text((10,12),f'동쪽 {el}',font=F,fill=(200,200,200));d.text((W+10,12),f'남쪽 {lab}',font=F,fill=col)
    if kind!='hit3': d.rectangle([W,56,2*W-1,W+55],outline=(255,200,90),width=4)
    fr.append(o.convert('P',palette=Image.ADAPTIVE))
fr[0].save(f'{P}_east_vs_south_16fps.gif',save_all=True,append_images=fr[1:],duration=62,loop=0)
fr[0].save(f'{P}_east_vs_south_6fps.gif',save_all=True,append_images=fr[1:],duration=166,loop=0)
cols={c[:3] for c in sheet.getdata() if c[3]==255}
print('불투명 색 수',len(cols))
