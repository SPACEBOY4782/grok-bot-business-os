#!/usr/bin/env python3
"""DESK DOG webtoon Reel builder v2 ("fun" build: punch-in cuts, flash, SFX audio).

Usage:
    python3 webtoon_fun.py ep01           # render the full Reel
    python3 webtoon_fun.py ep01 0 30 60   # preview PNG frames

Path overrides (optional environment variables):
    STRENGTH_FILE_ROOT       directory that contains episode folders (ep01, ep02, ...)
    STRENGTH_FILE_FONT_DIR   Google-fonts style directory with Poppins/, Bangers/, Comic Neue/
    STRENGTH_FILE_SFX_DIR    directory of short SFX wav files (defaults to ./sfx next to this script)
"""
import math, os, sys, subprocess, importlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; FPS=30
OR=(255,106,19); DARK=(18,18,18); CREAM=(255,243,224); YEL=(255,205,40); WH=(255,255,255)
TOOLS_DIR = Path(__file__).resolve().parent
SERIES_ROOT = Path(os.environ.get("STRENGTH_FILE_ROOT", TOOLS_DIR.parent)).resolve()
GF = os.environ.get("STRENGTH_FILE_FONT_DIR", "/usr/share/fonts/truetype/sand-box/google/")
if not GF.endswith("/"):
    GF = GF + "/"
SFX_DIR = Path(os.environ.get("STRENGTH_FILE_SFX_DIR", TOOLS_DIR / "sfx")).resolve()
_fc={}
def font(sz,w='ExtraBold'):
    k=(sz,w)
    if k not in _fc:
        p={'Bangers':GF+'Bangers/Bangers-Regular.ttf','Comic':GF+'Comic Neue/ComicNeue-Bold.ttf'}.get(w,GF+f'Poppins/Poppins-{w}.ttf')
        _fc[k]=ImageFont.truetype(p,sz)
    return _fc[k]
def eob(x,s=1.8):
    x=min(max(x,0),1); x-=1; return 1+(s+1)*x**3+s*x**2
def eo(x): x=min(max(x,0),1); return 1-(1-x)**3
def eio(x): x=min(max(x,0),1); return x*x*(3-2*x)

ep=sys.argv[1]; ROOT=str(SERIES_ROOT / ep) + '/'
sys.path.insert(0,ROOT); C=importlib.import_module('cfg')
PANELS={k:Image.open(ROOT+'_build/'+v).convert('RGB') for k,v in C.PANELS.items()}

# ---------- static layers ----------
PX,PY,PW,PH=40,385,1000,1333   # panel box
def make_bg():
    im=Image.new('RGB',(W,H),(28,28,34)); d=ImageDraw.Draw(im)
    # halftone dots
    for y in range(120,1760,26):
        for x in range((y//26)%2*13,W,26):
            d.ellipse([x-3,y-3,x+3,y+3],fill=(40,40,48))
    d.rectangle([0,0,W,110],fill=DARK)
    d.text((40,55),'THE STRENGTH FILE',font=font(40),fill='white',anchor='lm')
    d.rounded_rectangle([W-330,22,W-40,88],radius=33,fill=OR)
    d.text((W-185,57),C.BADGE,font=font(34),fill='white',anchor='mm')
    d.rectangle([0,1760,W,H],fill=DARK)
    d.text((W//2,1822),'@thestrengthfile',font=font(46),fill='white',anchor='mm')
    d.text((W//2,1878),C.FOOT,font=font(28,'Medium'),fill=(200,200,200),anchor='mm')
    return im.convert('RGBA')
BG=make_bg()

def panel_img(key,t,dur,kb):
    """Ken Burns crop of a panel -> PWxPH with black border"""
    src=PANELS[key]; sw,sh=src.size
    z0,z1,(fx0,fy0),(fx1,fy1)=kb
    u=eio(t/dur); z=z0+(z1-z0)*u; fx=fx0+(fx1-fx0)*u; fy=fy0+(fy1-fy0)*u
    cw,ch=sw/z,sh/z; cx=min(max(fx*sw,cw/2),sw-cw/2); cy=min(max(fy*sh,ch/2),sh-ch/2)
    im=src.resize((PW,PH),Image.BICUBIC,box=(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2)).convert('RGBA')
    d=ImageDraw.Draw(im); d.rectangle([0,0,PW-1,PH-1],outline=DARK,width=10)
    return im

def wrap(text,f,maxw):
    out=[]
    for para in text.split('\n'):
        words=para.split(' '); cur=''
        for w_ in words:
            tt=(cur+' '+w_).strip()
            if f.getlength(tt)<=maxw or not cur: cur=tt
            else: out.append(cur); cur=w_
        out.append(cur)
    return out

def paste_c(base,layer,cx,cy,scale=1.0,alpha=1.0,rot=0):
    if scale<=0.01 or alpha<=0.01: return
    l=layer
    if rot: l=l.rotate(rot,expand=True,resample=Image.BICUBIC)
    if scale!=1: l=l.resize((max(1,int(l.width*scale)),max(1,int(l.height*scale))),Image.BICUBIC)
    if alpha<1:
        a=l.getchannel('A').point(lambda v:int(v*alpha)); l=l.copy(); l.putalpha(a)
    base.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))

def text_block(lines,size,fontw,maxw,colors=None,align='mm',lh=1.12):
    """lines: list of (text,color). returns RGBA layer"""
    f=font(size,fontw); rows=[]
    for txt,col in lines:
        for r in wrap(txt,f,maxw): rows.append((r,col))
    asc,desc=f.getmetrics(); rh=int((asc+desc)*lh)
    wmax=max(int(f.getlength(r)) for r,_ in rows)
    im=Image.new('RGBA',(wmax+20,rh*len(rows)+20),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,(r,col) in enumerate(rows):
        d.text((im.width//2,10+i*rh+rh//2),r,font=f,fill=col,anchor='mm')
    return im

def caption_box(lines,size=62,fontw='ExtraBold',fill=(18,18,18,240),maxw=900,pad=(36,22),tag=None,tagfill=OR):
    tb=text_block(lines,size,fontw,maxw)
    bw,bh=tb.width+2*pad[0],tb.height+2*pad[1]
    top=46 if tag else 0
    im=Image.new('RGBA',(max(bw,10),bh+top),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,top,bw-1,top+bh-1],28,fill=fill)
    im.alpha_composite(tb,(pad[0],top+pad[1]))
    if tag:
        tf=font(30,'Black'); tw=int(tf.getlength(tag))+40
        d.rounded_rectangle([24,0,24+tw,62],22,fill=tagfill)
        d.text((24+tw//2,31),tag,font=tf,fill='white',anchor='mm')
    return im

def bubble(text,size=50,maxw=560,tail=(0.3,1),fill=(255,255,255),fg=DARK,shape='round',fontw='Comic'):
    tb=text_block([(text,fg)],size,fontw,maxw,lh=1.05)
    bw,bh=tb.width+80,tb.height+50; T=70
    im=Image.new('RGBA',(bw+2*T,bh+2*T),(0,0,0,0)); d=ImageDraw.Draw(im)
    x0,y0,x1,y1=T,T,T+bw,T+bh
    tx=x0+bw*tail[0]
    if tail[1]==1: pts=[(tx-30,y1-10),(tx+30,y1-10),(tx-10+(-40 if tail[0]<0.5 else 40),y1+T-6)]
    else: pts=[(tx-30,y0+10),(tx+30,y0+10),(tx-10+(-40 if tail[0]<0.5 else 40),y0-T+6)]
    if shape=='spiky':
        cx,cy=(x0+x1)/2,(y0+y1)/2; rx,ry=bw/2+18,bh/2+18; n=22; poly=[]
        for i in range(n*2):
            a=math.pi*i/n; r=1.0 if i%2==0 else 0.84
            poly.append((cx+rx*r*math.cos(a),cy+ry*r*math.sin(a)))
        d.polygon(poly,fill=fill,outline=DARK,width=7)
    else:
        d.polygon(pts,fill=fill,outline=DARK,width=7)
        d.ellipse([x0-20,y0-8,x1+20,y1+8],fill=fill,outline=DARK,width=7) if shape=='oval' else d.rounded_rectangle([x0,y0,x1,y1],46,fill=fill,outline=DARK,width=7)
        # hide tail seam
        d.polygon([(pts[0][0]+7,pts[0][1]-4),(pts[1][0]-7,pts[1][1]-4),(pts[2][0],pts[2][1]-16 if tail[1]==1 else pts[2][1]+16)],fill=fill)
    im.alpha_composite(tb,(x0+40,y0+25))
    return im

_cache={}
def layer(key,fn):
    if key not in _cache: _cache[key]=fn()
    return _cache[key]

def pop(t,delay,dur=0.3,s=2.2): return eob((t-delay)/dur,s)

# ---------- scene renderer ----------
def render_scene(i,t):
    sc=C.SCENES[i]; f=BG.copy()
    # panel
    sh=0
    if sc.get('shake') and sc['shake'][0]<=t<=sc['shake'][0]+sc['shake'][1]:
        sh=int(12*math.sin(t*90))
    p=panel_img(sc['panel'],t,sc['d'],sc['kb'])
    f.alpha_composite(p,(PX+sh,PY))
    # overlays
    for j,o in enumerate(sc['over']):
        k=o['k']; dl=o.get('at',0)
        if t<dl: continue
        if k=='top':      # caption at top zone (static from frame 0 if at==0)
            L=layer((i,j),lambda:caption_box(o['lines'],o.get('size',64),maxw=o.get('maxw',940),tag=o.get('tag')))
            u=1 if o.get('instant') else pop(t,dl,0.28,1.6)
            paste_c(f,L,540,o.get('y',262 if o.get('tag') else 245),scale=u,alpha=min(1,u*2))
        elif k=='box':
            L=layer((i,j),lambda:caption_box(o['lines'],o.get('size',54),o.get('w','ExtraBold'),fill=o.get('fill',(18,18,18,238)),maxw=o.get('maxw',880),tag=o.get('tag'),tagfill=o.get('tagfill',OR)))
            u=pop(t,dl,0.3,1.8)
            paste_c(f,L,o.get('x',540),o['y'],scale=u,alpha=min(1,u*2),rot=o.get('rot',0))
        elif k=='bubble':
            L=layer((i,j),lambda:bubble(o['text'],o.get('size',50),o.get('maxw',560),o.get('tail',(0.3,1)),fill=o.get('fill',(255,255,255)),fg=o.get('fg',DARK),shape=o.get('shape','round')))
            u=pop(t,dl,0.3,2.4)
            paste_c(f,L,o['x'],o['y'],scale=u,alpha=min(1,u*2),rot=o.get('rot',0))
        elif k=='sfx':
            L=layer((i,j),lambda:sfx(o['text'],o.get('size',120),o.get('fill',YEL)))
            u=pop(t,dl,0.25,3)
            paste_c(f,L,o['x'],o['y'],scale=u,alpha=min(1,u*2),rot=o.get('rot',-8))
        elif k=='chip':
            L=layer((i,j),lambda:chip(o['text'],o.get('size',44)))
            u=pop(t,dl,0.3,2.2)
            paste_c(f,L,o['x'],o['y'],scale=u,alpha=min(1,u*2),rot=o.get('rot',-4))
    fl=sc.get('flash')
    if fl and t<fl:
        a=int(200*(1-t/fl)); ov=Image.new('RGBA',(W,H),(255,255,255,a)); f.alpha_composite(ov)
    return f

def sfx(text,size,fill):
    fnt=font(size,'Bangers'); tw=int(fnt.getlength(text)); asc,desc=fnt.getmetrics()
    im=Image.new('RGBA',(tw+60,asc+desc+60),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((im.width//2,im.height//2),text,font=fnt,fill=fill,anchor='mm',stroke_width=10,stroke_fill=DARK)
    return im
def chip(text,size):
    fnt=font(size,'ExtraBold'); tw=int(fnt.getlength(text))
    im=Image.new('RGBA',(tw+60,size+44),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,im.width-1,im.height-1],24,fill=YEL,outline=DARK,width=5)
    d.text((im.width//2,im.height//2),text,font=fnt,fill=DARK,anchor='mm'); return im

starts=[]; c=0
for s in C.SCENES: starts.append(c); c+=s['d']
TOTAL=c; TR=0.32
def render(ti):
    idx=max(i for i,s in enumerate(starts) if ti>=s-1e-9); t=ti-starts[idx]
    cur=render_scene(idx,t)
    # webtoon scroll transition into next scene during last TR seconds
    d=C.SCENES[idx]['d']
    if idx+1<len(C.SCENES) and t>d-TR and not C.SCENES[idx+1].get('cut'):
        u=eio((t-(d-TR))/TR); nxt=render_scene(idx+1,0.0)
        top=110; bot=1760; hgt=bot-top; off=int(hgt*u)
        out=cur.copy()
        a=cur.crop((0,top+off,W,bot)); b=nxt.crop((0,top,W,top+off))
        out.paste(a,(0,top)); out.paste(b,(0,bot-off))
        return out
    return cur

if __name__=='__main__':
    B=ROOT+'_build/'
    if len(sys.argv)>2:
        for fr in sys.argv[2:]: render(int(fr)/FPS).convert('RGB').save(B+f'pv_{fr}.png')
        sys.exit()
    n=int(round(TOTAL*FPS)); silent=B+'silent.mp4'; out=ROOT+C.OUT
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-crf','17','-preset','medium',silent],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(render(i/FPS).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); dur=n/FPS
    gain=C.MUSIC_GAIN
    if gain=='auto':   # measure the faded segment, then set gain so the mix lands at -20 LUFS
        import re
        r=subprocess.run(['ffmpeg','-nostats','-ss',str(C.MUSIC_SS),'-i',C.MUSIC,'-filter_complex',f'[0:a]atrim=0:{dur},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.3,afade=t=out:st={dur-1.6}:d=1.6,ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
        I=float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',r)[-1]); gain=round(-20.0-I-2.6,2)   # -1 dB calibration: AAC + limiter + fades measured ~+1 LU hotter than the raw segment
    SF=str(SFX_DIR) + '/'
    evs=[]
    for si,sc in enumerate(C.SCENES):
        for (dt,name) in sc.get('snd',[]): evs.append((starts[si]+dt,name))
    ins=['-i',silent,'-ss',str(C.MUSIC_SS),'-i',C.MUSIC]
    fc=f'[1:a]atrim=0:{dur},asetpts=PTS-STARTPTS,volume={gain}dB,afade=t=in:st=0:d=0.3,afade=t=out:st={dur-1.6}:d=1.6,aformat=sample_rates=44100:channel_layouts=stereo[m]'
    labs='[m]'
    for k,(tt,name) in enumerate(evs):
        ins+=['-i',SF+name+'.wav']; ms=int(tt*1000)
        fc+=f';[{k+2}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=-8dB,adelay={ms}|{ms}[s{k}]'; labs+=f'[s{k}]'
    fc+=f';{labs}amix=inputs={len(evs)+1}:duration=first:normalize=0,alimiter=limit=0.89[a]'
    subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t',f'{dur}','-movflags','+faststart',out],check=True)
    print('gain',gain)
    os.remove(silent); print('done',dur,out)
