#!/usr/bin/env python3
"""Fits the filmed demo to the voice: holds each page until its words are done. No filming needed if only the voice changes.
   fit.py <frames folder> <voice.wav, 16-bit> <louder voice.wav>     (rewrites nothing: adds fitted/list.json beside the frames)
   CLICK: when each page's button is pressed, in seconds of the voice recording. Set these from its transcript."""
import json,sys,os,wave,array
from times import OPEN,START,END,CUTS,PAUSES,QUIET,film
GAIN=10**(4/20)                     # 4 dB louder
CLICK={0:52.4,1:57.3,2:90.2,3:101.1,4:108.4,5:122.3,6:141.1,7:165.6,8:172.2,9:195.3}
SPEED={8:1.85}                      # submit, approve and ship: faster than life, to fit the words
OPENS={}                            # {page: (from, to)}: a panel that finished opening after its button was ringed: play that part first (seconds of film),
RIGHT=2346                          # with the right side, from this pixel on, as it was before the ring
WATCH_END=71.2                      # stay on the diagram until "so let's look at it"
d=sys.argv[1]; j=json.load(open(d+'/list.json')); fr=j['frames']; t0=fr[0][0]
CLICK={k:film(v) for k,v in CLICK.items()}; WATCH_END=film(WATCH_END); m={(w,i):t-t0 for t,w,i in j['marks']}; seg=[]      # film from, film to, out from, speed
def add(a,b,o,s=1): seg.append((a,b,o,s)); return o+(b-a)/s
out=0; last=max(CLICK)
for i in range(last+1):
    if i in OPENS:
        a,b=OPENS[i]; from PIL import Image
        side=Image.open(d+'/'+[f for f in fr if f[0]-t0<=m['ring',i]-.05][-1][1]).crop((RIGHT,0,3200,1800)); new=[]
        for t,n in fr:
            if a<t-t0<=b: p=Image.open(d+'/'+n); p.paste(side,(RIGHT,0)); q=n.replace('.jpg','-open.jpg'); p.save(d+'/'+q,quality=95,subsampling=0); new.append([t-t0-a+m['ready',i],q])
        fr=sorted([f for f in fr if not m['ready',i]<f[0]-t0<=m['ring',i]]+[[t+t0,q] for t,q in new])
        fr=[[t,new[-1][1] if m['ring',i]<t-t0<=b else n] for t,n in fr]
    ring=CLICK[i]-(m['click',i]-m['ring',i]); e=add(m['ready',i] if i else 0,m['ring',i],out)
    if e>ring+.05: seg[-1]=(m['ring',i]-max(0,ring-out),m['ring',i],out,1); print('page',i,'short by %.1fs'%(e-ring))
    if i==1: add(m['ring',1],m['watch',1],ring); out=add(m['watch',1],m['ready',2],WATCH_END)
    else:
        o=add(m['ring',i],m['click',i],ring); out=add(m['click',i],m['ready',i+1],o,SPEED.get(i,1))
    print('page %2d is up at %5.1f'%(i+1,out))
add(m['ready',last+1],m['end',last+1],out)
res=[]
for k,(a,b,o,s) in enumerate(seg):
    held=[f for f in fr if f[0]-t0<=a][-1]; res.append([o,held[1]])
    res+=[[o+(t-t0-a)/s,n] for t,n in fr if a<t-t0<=b]
assert all(x[0]<=y[0]+.05 for x,y in zip(res,res[1:])),'times go backwards'
os.makedirs(d+'/fitted',exist_ok=True); json.dump({'frames':[[t,'../'+n] for t,n in res],'end':film(END)},open(d+'/fitted/list.json','w'))
w=wave.open(sys.argv[2]); r=w.getframerate(); a=array.array('h')
def take(x,s): w.setpos(int((x+OPEN)*r)); a.extend(array.array('h',w.readframes(int(s*r))))
x=START
for y,z,s in sorted([(p,q,0) for p,q in CUTS]+[(p,p,s) for p,s in PAUSES])+[(END,END,0)]:
    take(x,y-x); assert s<=3; take(QUIET,s); x=z
o=wave.open(sys.argv[3],'wb'); o.setparams((1,2,r,0,'NONE','')); o.writeframes(array.array('h',[max(-32767,min(32767,int(x*GAIN))) for x in a]).tobytes()); print('length %.1fs'%film(END))
