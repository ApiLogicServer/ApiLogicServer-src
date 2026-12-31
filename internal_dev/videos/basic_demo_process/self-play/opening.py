#!/usr/bin/env python3
"""Opens the film with a picture of a window, then fades to the first page. Run after fit.py. Needs Pillow (the Manager's venv has it).
   opening.py <picture.png> <frames folder> <second of the film at which the page appears>"""
import json,sys
from PIL import Image,ImageDraw,ImageFilter
BOX=(113,77,2209,1441); R=42         # the window inside the picture, without its black surround, and its corner radius
FADE=.5
pic,d,until=sys.argv[1],sys.argv[2]+'/fitted',float(sys.argv[3]); j=json.load(open(d+'/list.json')); fr=j['frames']
first=[f for f in fr if f[0]<=until][-1]; page=Image.open(d+'/'+first[1]).convert('RGB'); W,H=page.size
w=Image.open(pic).convert('RGB').crop(BOX); m=Image.new('L',(w.width*2,w.height*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),R*2,fill=255)
h=int(H*.92); size=(int(w.width*h/w.height),h); w=w.resize(size,Image.LANCZOS); m=m.resize(size,Image.LANCZOS); at=((W-size[0])//2,(H-h)//2)
bg=Image.new('RGB',(W,H),'#e9e5f2'); sh=Image.new('L',(W,H),0); sh.paste(m.point(lambda v:v*70//255),(at[0],at[1]+14)); bg.paste('#2b1a4d',(0,0),sh.filter(ImageFilter.GaussianBlur(24))); bg.paste(w,at,m)
bg.save(d+'/open.jpg',quality=95,subsampling=0); new=[[0,'open.jpg']]; n=int(FADE*30)
for i in range(1,n):
    Image.blend(bg,page,i/n).save(f'{d}/open{i}.jpg',quality=95,subsampling=0); new.append([until-FADE+i/30,f'open{i}.jpg'])
j['frames']=new+[[until,first[1]]]+[f for f in fr if f[0]>until]; json.dump(j,open(d+'/list.json','w'))
