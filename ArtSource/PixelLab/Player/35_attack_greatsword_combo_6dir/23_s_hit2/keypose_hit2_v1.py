"""11/25 남쪽 2타(올려베기) 핵심 포즈 3장. 움직임 = 승인 6방향 막대기(01_stick/stick_poses.json, south 9~16번) 손·검 각도,
외형 = 남쪽 3타 v6 부품(팔 v2·어깨 망토·옆모습 태양 문양·다리 앞뒤). 효과 없음.
연결: f1 = 승인 남쪽 1타 f8(그대로), f8 = 승인 남쪽 3타 v6 f1(그대로)."""
import os,sys,json
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__))
T3=os.path.join(HERE,'..','22_s_hit3_pmm_trial')
sys.path.insert(0,T3)
src=open(os.path.join(T3,'build_v6.py'),encoding='utf-8').read()
ns={'__file__':os.path.join(T3,'build_v6.py')}
exec(src[:src.index('\nP={')],ns)          # 부품 함수만(stride·sun_layer·mantle·band·K·BF) 가져옴
K,BF,stride,sun_layer,mantle,SUN_AT=ns['K'],ns['BF'],ns['stride'],ns['sun_layer'],ns['mantle'],ns['SUN_AT']
stick=json.load(open(os.path.join(HERE,'..','01_stick','stick_poses.json'),encoding='utf-8'))['south']
# k: 막대기 번호(26장 중), 손, 오른·왼 팔꿈치, 검 각도, 화면 길이, 윗몸, 어깨 내림, 망토 지연·펼침, 검 위치, 다리(앞발↓,뒷발↑,옆)
KP={'f2 pull':(10,(55,82),(47,77),(59,77),328,14,3,2,2,0.04,'front',(3,2,1)),
    'f3 hit':(11,(51,75),(44,72),(58,72),119,19,1,0,0,0.02,'front',(4,3,1)),
    'f4 raise':(12,(50,65),(43,70),(59,70),97,24,0,0,1,0.01,'back',(2,2,0))}
body0,cape0=BF.body_base();SH0=(K.SH_R,K.SH_L);out={}
os.makedirs(f'{HERE}/keypose_v1/layers',exist_ok=True)
for name,(si,hand,er,el,ang,Ls,dy,shd,lag,flare,where,st) in KP.items():
    s=stick[si-1];print(name,'stick hands',s['handR'],s['handL'],'angle',s['angle'],'| 사용',hand,ang)
    K.SH_R,K.SH_L=(SH0[0][0],SH0[0][1]+shd),(SH0[1][0],SH0[1][1]+shd)
    cape=stride(BF.despeckle(K.cape_pose(cape0,dy,lag,flare)),*st);body=stride(BF.despeckle(K.shift(body0,dy)),*st)
    arms=K.arms(hand,er,el);sw=BF.sword(hand,ang,Ls)
    L=[cape]+([sw] if where=='back' else [])+[body,arms,mantle(cape,dy),sun_layer(SUN_AT[0],SUN_AT[1]+dy)]+([sw] if where=='front' else [])
    c=Image.new('RGBA',(104,104))
    for l in L: c.alpha_composite(l)
    tag=name.split()[0];c.save(f'{HERE}/keypose_v1/s_hit2_{tag}.png');out[name]=c
K.SH_R,K.SH_L=SH0
seq=[('f1 = hit1 f8 (approved)',Image.open(os.path.join(HERE,'..','20_s_rotate_trial','approved_s_hit1','frame_08.png')).convert('RGBA'))]+list(out.items())+[('f8 = hit3 f1 (approved)',Image.open(os.path.join(T3,'approved_s_hit3_v6','frames','frame_01.png')).convert('RGBA'))]
s=5;cw,ch=64,84;im=Image.new('RGBA',(cw*s*5,ch*s+16),(40,40,48,255));d=ImageDraw.Draw(im)
for i,(n,c) in enumerate(seq):
    x=i*cw*s;im.alpha_composite(c.crop((20,16,84,100)).resize((cw*s,ch*s),Image.NEAREST),(x,16));d.text((x+3,2),n,fill=(255,255,0,255))
    d.line([x,16+(94-16)*s,x+cw*s,16+(94-16)*s],fill=(60,120,255,255))
im.save(f'{HERE}/keypose_v1/hit2_keyposes_x5.png')
g=[Image.alpha_composite(Image.new('RGBA',(104,104),(40,40,48,255)),c).resize((416,416),Image.NEAREST) for _,c in seq]
g[0].save(f'{HERE}/keypose_v1/hit2_keys_4fps_x4.gif',save_all=True,append_images=g[1:],duration=300,loop=0,disposal=2)
