#!/usr/bin/env python3
"""Adds callouts, timed to the voice. Run after fit.py (and opening.py). Needs Pillow.   callouts.py <frames folder>
   Each: from, to (seconds of the voice recording), area to keep bright, words, where the words go, style.
   Positions are for a 1600 x 900 page. *Word* is yellow. Style 'warn' is for AI alone. One at a time, five or so words."""
import json,sys,bisect
from concurrent.futures import ProcessPoolExecutor
from times import film,intro
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FADE=.27; DIM=.24
C=[
 (intro(11.1),intro(15.1),(290,380,1268,716),'VS Code\'s Agent window:\njust a conversation',(780,235)),
 (intro(15.4),intro(18.9),(290,380,1268,716),'*Business users* or *devs*,\non one project',(780,235)),
 (intro(19.15),intro(23.5),None,'An enterprise-class system\nAPI  ·  Logic  ·  Security  ·  Integration',(780,235)),
 (intro(24.5),intro(36.1),None,'*Governance*',(780,190),'key',84),      # key words, in blank space: each appears as it is said, and stays. Nothing is covered or dimmed
 (intro(26.6),intro(36.1),None,'Read',(519,268),'key',60),(intro(27.7),intro(36.1),None,'Trust',(651,268),'key',60),
 (intro(28.65),intro(36.1),None,'Maintain',(807,268),'key',60),(intro(33.9),intro(36.1),None,'With proof',(1002,268),'key',60),
 (34.4,35.8,(24,130,1160,288),'',0),(35.8,37.1,(24,295,1160,542),'',0),(37.1,39.1,(24,548,1160,612),'',0),
 (39.6,42.0,(24,130,1160,612),'No screens, no code',(590,690)),
 (42.5,46.7,(1185,365,1590,775),'Explains each step',(960,560)),
 (46.9,51.8,(24,55,1010,87),'Your stack: Postgres, SQL Server, Oracle, Kafka',(560,175)),
 (55.1,57.2,(4,4,1166,896),'This app, from that page',(585,680)),
 (61.4,63.9,(1198,12,1580,312),'The logic behind it',(960,190)),
 (64.0,65.3,(1200,222,1408,312),'Price the order',(1010,265)),(65.3,67.0,(1200,16,1408,92),'Check the credit',(1010,130)),
 (67.4,71.5,(1198,12,1580,312),'Most of the work,\nand most of the risk',(950,190)),
 (76.4,84.9,(4,110,1166,896),'AI alone: about 200 lines, tangled\nReal systems: 10 to 100 times this',(885,420),'warn'),
 (91.0,95.9,(298,551,1150,675),'5 rules you can *read*',(720,455)),
 (96.6,100.3,(298,676,1150,741),'AI closed a gap, and said so',(720,820)),
 (104.2,108.2,(18,518,1150,700),'Every other path must work, too',(585,790)),
 (115.3,119.3,(18,518,1150,700),'The rules run them all',(585,790)),
 (119.9,122.0,(840,552,1145,624),'AI alone missed two',(960,760),'warn'),
 (123.0,(125.3,4.7),(16,583,1152,708),'You can *trust* the rules',(585,790),'promise'),        # the high point: the engine's promise,
 ((125.3,.1),(125.3,1.4),(18,620,392,706),(16,583,1152,708),0,'part'),                      # then its three reasons, one by one, in the pause
 ((125.3,1.4),(125.3,2.7),(400,620,748,706),(16,583,1152,708),0,'part'),
 ((125.3,2.7),(125.3,4.0),(780,620,1150,706),(16,583,1152,708),0,'part'),
 (130.2,137.1,(1192,583,1582,752),'Ask what it decided,\nand what to check',(985,765)),
 (137.6,140.3,(1192,583,1582,752),'Human in the loop',(985,745)),
 (150.4,155.4,(330,106,1112,150),'*Maintain*: change the requirement',(700,235)),
 (155.9,158.2,(40,195,1112,305),'Adds the column',(700,390)),
 (158.4,165.4,(1195,606,1590,642),'Only the affected rules,\nthen all 62 tests',(985,670)),
 (176.6,180.5,(1230,112,1572,182),'The right people,\nwith a deadline',(1010,300)),
 (182.6,185.9,(1195,292,1580,336),'A Kafka message',(1010,314)),
 (189.3,194.5,(1192,466,1590,526),'',0),
 (196.4,198.0,(1194,190,1582,221),'*Read*',(1100,206)),(198.0,199.5,(1194,223,1582,273),'*Trust*',(1100,248)),(199.5,201.4,(1194,276,1582,328),'*Maintain*',(1085,302)),
 (203.7,209.7,(640,58,1150,597),'AI wrote the tests, and ran them',(890,690)),
 (210.3,212.4,(642,58,890,88),'',0),
 (212.8,216.3,(36,821,436,853),'A program, not AI',(640,837)),
 (217.0,221.5,(22,58,1150,597),'Requirement  →  rules  →  tests',(585,690)),
 (222.0,228.5,None,'Read it',(402,690),'key',60),(222.9,228.5,None,'Trust it',(560,690),'key',60),(224.35,228.5,None,'Maintain it',(744,690),'key',60),
]
W,H,Z=3200,1800,2
def font(n): return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',n)
def part(c):                          # inside a lit area, keep one part bright
    a,b=[[v*Z for v in x] for x in (c[3],c[2])]; k=Image.new('L',(W,H),0); d=ImageDraw.Draw(k); d.rounded_rectangle([a[0]+8,a[1]+8,a[2]-8,a[3]-8],14,fill=120); d.rounded_rectangle(b,16,fill=0)
    o=Image.merge('RGBA',[Image.new('L',(W,H),0)]*3+[k]); ImageDraw.Draw(o).rounded_rectangle(b,16,outline=(38,104,94,255),width=8); return o
def key(c):                           # one key word on a small label, its own layer
    o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); f=font(c[6]); hi='*' in c[3]; t=c[3].replace('*',''); w=d.textlength(t,font=f)+72; h=f.size*1.6; x,y=c[4][0]*Z-w/2,c[4][1]*Z-h/2
    d.rounded_rectangle((x,y,x+w,y+h),20,fill=(38,104,94,255)); d.text((x+w/2,y+h/2),t,font=f,fill=(255,228,92,255) if hi else (255,255,255,255),anchor='mm'); return o
def overlay(c):
    if c[5:]==('part',): return part(c)
    if c[5:6]==('key',): return key(c)
    box,words,at=c[2:5]; warn=c[5:]==('warn',); o=Image.new('RGBA',(W,H),(0,0,0,0))
    bg,fg,hi=((255,222,60,255),(45,35,20,255),(45,35,20,255)) if warn else ((38,104,94,255),(255,255,255,255),(255,228,92,255))
    line=(232,176,0,255) if warn else bg
    if box:
        b=[v*Z for v in box]; k=Image.new('L',(W,H),int(255*(.42 if c[5:]==('promise',) else DIM))); ImageDraw.Draw(k).rounded_rectangle(b,20,fill=0)
        o=Image.merge('RGBA',[Image.new('L',(W,H),0)]*3+[k]); ImageDraw.Draw(o).rounded_rectangle(b,20,outline=line,width=8)
    elif c[5:]==('dim',): o=Image.new('RGBA',(W,H),(0,0,0,130))
    if words:
        f=font(52 if box else 64); L=words.split('\n'); d=ImageDraw.Draw(o); plain=[l.replace('*','') for l in L]; lh=int(f.size*1.4)
        w=max(d.textlength(p,font=f) for p in plain)+88; h=lh*len(L)+52; x,y=at[0]*Z-w/2,at[1]*Z-h/2; x=max(16,min(W-16-w,x))
        r=[x,y,x+w,y+h]; g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
        if box:                       # a pointer from the words to the nearest edge of the area
            cx,cy=x+w/2,y+h/2; px,py=max(b[0]+40,min(b[2]-40,cx)),max(b[1]+16,min(b[3]-16,cy))
            if r[1]>b[3]: py=b[3]; q=[(cx-34,r[1]+4),(cx+34,r[1]+4),(px,py)]
            elif r[3]<b[1]: py=b[1]; q=[(cx-34,r[3]-4),(cx+34,r[3]-4),(px,py)]
            elif r[2]<b[0]: px=b[0]; q=[(r[2]-4,cy-28),(r[2]-4,cy+28),(px,py)]
            elif r[0]>b[2]: px=b[2]; q=[(r[0]+4,cy-28),(r[0]+4,cy+28),(px,py)]
            else: q=None
            if q: gd.polygon(q,fill=bg)
        gd.rounded_rectangle(r,22,fill=bg); sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(g.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v:v*95//255))
        o=Image.alpha_composite(Image.alpha_composite(o,sh),g); d=ImageDraw.Draw(o); ty=y+26+(lh-f.size)/2-4
        for l,p in zip(L,plain):
            tx=x+(w-d.textlength(p,font=f))/2
            for i,s in enumerate(l.split('*')): d.text((tx,ty),s,font=f,fill=hi if i%2 else fg); tx+=d.textlength(s,font=f)
            ty+=lh
    return o
def init(): global cache; cache={}
def make(a):
    d,out,base,on=a; im=Image.open(d+'/'+base).convert('RGB')
    for k,al in on:
        if k not in cache:
            if len(cache)>7: cache.clear()
            cache[k]=overlay(C[k])
        o=cache[k]; m=o.getchannel('A'); m=m if al>=1 else m.point(lambda v:int(v*al)); im.paste(o.convert('RGB'),(0,0),m)
    im.save(f'{d}/{out}',quality=94,subsampling=0)
if __name__=='__main__':
    d=sys.argv[1]+'/fitted'; j=json.load(open(d+'/list.json')); fr=j['frames']; ft=[f[0] for f in fr]; T=set(ft)
    C[:]=[(film(c[0]),film(c[1]))+c[2:] for c in C]
    for a,b in zip(C,C[1:]): assert a[1]<=b[0] or b[5:]==('part',) or b[5:6]==('key',),a
    for c in C:
        for e in (c[0],c[1]-FADE): T|={round(e+i/30,4) for i in range(int(FADE*30)+2)}
    jobs={}; res=[]
    for t in sorted(x for x in T if 0<=x<=j['end']):
        base=fr[max(0,bisect.bisect_right(ft,t+1e-6)-1)][1]; v=t; on=[]
        for k,c in enumerate(C):
            if c[0]<=v<c[1]:
                al=round(min(1,(v-c[0])/FADE,(c[1]-v)/FADE)*8)/8
                if al>0: on.append((k,al))
        if on:
            key=(base,tuple(on)); n=jobs.setdefault(key,f'co{len(jobs):05d}.jpg')
        else: n=base
        if not res or res[-1][1]!=n: res.append([t,n])
    with ProcessPoolExecutor(8,initializer=init) as p: list(p.map(make,[(d,n,b,on) for (b,on),n in jobs.items()],chunksize=12))
    j['frames']=res; json.dump(j,open(d+'/list.json','w')); print(len(C),'callouts,',len(jobs),'pictures')
