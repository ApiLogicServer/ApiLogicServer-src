#!/usr/bin/env python3
"""Did each page finish moving before fit.py holds it?   settled.py <frames folder>"""
import json,sys
from PIL import Image,ImageChops,ImageStat
d=sys.argv[1]; j=json.load(open(d+'/list.json')); fr=j['frames']; t0=fr[0][0]; m={(w,i):t-t0 for t,w,i in j['marks']}; bad=0
im=lambda f: Image.open(d+'/'+f[1]).convert('L').resize((400,225)).crop((0,0,290,225))      # the left side: the button ring is on the right
at=lambda t:[f for f in fr if f[0]-t0<=t][-1]
for i in range(max(i for w,i in m)):
    x=ImageStat.Stat(ImageChops.difference(im(at(m['ring',i])),im(at(m['click',i]-.02)))).mean[0]; bad+=x>.3; print('page %2d %s'%(i,'STILL MOVING' if x>.3 else 'settled'))
sys.exit(bad>0)
