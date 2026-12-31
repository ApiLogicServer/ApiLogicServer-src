#!/usr/bin/env python3
"""Opens the film with a picture of a window, then fades to the first page. Run after fit.py. Needs Pillow (the Manager's venv has it).
   opening.py <picture.png> <frames folder> <second of the film at which the page appears>
   With two more seconds, a title card comes first: <its second line appears> <the picture appears>"""
import json,sys
from PIL import Image,ImageDraw,ImageFilter,ImageFont
BOX=(113,77,2209,1441); R=42         # the window inside the picture, without its black surround, and its corner radius
FADE=.5
pic,d,until=sys.argv[1],sys.argv[2]+'/fitted',float(sys.argv[3]); j=json.load(open(d+'/list.json')); fr=j['frames']
first=[f for f in fr if f[0]<=until][-1]; page=Image.open(d+'/'+first[1]).convert('RGB'); W,H=page.size
w=Image.open(pic).convert('RGB').crop(BOX); m=Image.new('L',(w.width*2,w.height*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),R*2,fill=255)
h=int(H*.92); size=(int(w.width*h/w.height),h); w=w.resize(size,Image.LANCZOS); m=m.resize(size,Image.LANCZOS); at=((W-size[0])//2,(H-h)//2)
bg=Image.new('RGB',(W,H),'#e9e5f2'); sh=Image.new('L',(W,H),0); sh.paste(m.point(lambda v:v*70//255),(at[0],at[1]+14)); bg.paste('#2b1a4d',(0,0),sh.filter(ImageFilter.GaussianBlur(24))); bg.paste(w,at,m)
ImageDraw.Draw(bg).rectangle((1240,456,1880,556),fill='white')          # VS Code's greeting ("Time to lock in, Val"): the key words go here
bg.save(d+'/open.jpg',quality=95,subsampling=0); new=[[0,'open.jpg']]
if len(sys.argv)>5:
    two,pict=map(float,sys.argv[4:6]); F=lambda n: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',n)
    def card(k):
        c=Image.new('RGB',(W,H),'#2b1a4d'); q=ImageDraw.Draw(c); f=F(112); t='AI can build a system from a prompt.'; q.text(((W-q.textlength(t,font=f))/2,640),t,font=f,fill='#cfc4e6' if k else 'white')
        if k:
            f=F(124); y=930; parts=['What does this do that ','AI alone',' doesn\'t?']; ws=[q.textlength(p,font=f) for p in parts]; x=(W-sum(ws)-60)/2
            q.text((x,y),parts[0],font=f,fill='white'); x+=ws[0]+6; q.rounded_rectangle((x,y-22,x+ws[1]+48,y+164),24,fill='#ffde3c'); q.text((x+24,y),parts[1],font=f,fill='#2d2314'); q.text((x+54+ws[1],y),parts[2],font=f,fill='white')
        return c
    c0,c1=card(0),card(1); c0.save(d+'/card0.jpg',quality=95,subsampling=0); c1.save(d+'/card1.jpg',quality=95,subsampling=0); new=[[0,'card0.jpg']]
    for at0,a,b,n0,last in ((two,c0,c1,'c','card1.jpg'),(pict,c1,bg,'d','open.jpg')):
        for i in range(1,10): Image.blend(a,b,i/10).save(f'{d}/{n0}{i}.jpg',quality=95,subsampling=0); new.append([at0+i/30,f'{n0}{i}.jpg'])
        new.append([at0+10/30,last])
n=int(FADE*30)
for i in range(1,n):
    Image.blend(bg,page,i/n).save(f'{d}/open{i}.jpg',quality=95,subsampling=0); new.append([until-FADE+i/30,f'open{i}.jpg'])
j['frames']=new+[[until,first[1]]]+[f for f in fr if f[0]>until]; json.dump(j,open(d+'/list.json','w'))
