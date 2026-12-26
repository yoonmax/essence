"""Conform the Cycles negative to 24 frames/s and prepare the gallery assets."""
from pathlib import Path
import cv2 as cv
import sys, os, subprocess
import numpy as np
from functools import lru_cache

cv.setNumThreads(3)
base=Path(__file__).resolve().parents[1]
os.chdir(base)
media=Path('web/public')
plates=Path('film/public/plates')
delivery=Path('deliverables')
lengths=dict(light=132,silk=168,liquid=192,glass=192,reveal=241,bottle=120,water=192)
loop=['silk','water','bottle']

def write(dest,img,quality=97):
    dest.parent.mkdir(exist_ok=True,parents=True)
    temp=dest.with_suffix('.tmp.jpg')
    assert cv.imwrite(str(temp),img,[cv.IMWRITE_JPEG_QUALITY,quality])
    temp.replace(dest)

def load(path):
    img=cv.imread(str(path))
    if img is None:raise FileNotFoundError(path)
    return img

@lru_cache(maxsize=4)
def grid(h,w):
    return np.dstack(np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)))

def between(A,B,count):
    """Bidirectional Dense Inverse Search. Warp each side using the opposing field."""
    if count<2:return
    h,w=A.shape[:2]
    # At slow camera speeds use full-size flow on the product lettering.
    factor=1 if w<=1920 else 2
    x,y=[cv.resize(cv.cvtColor(v,cv.COLOR_BGR2GRAY),(w//factor,h//factor),interpolation=cv.INTER_AREA) for v in (A,B)]
    dis=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
    dis.setFinestScale(1)
    dis.setVariationalRefinementIterations(3)
    def flow(x,y):
        f=dis.calc(x,y,None)
        return cv.resize(f,(w,h))*factor if factor!=1 else f
    fwd=flow(x,y);back=flow(y,x)
    xy=grid(h,w)
    def sample(im,field):
        return cv.remap(im,field,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT101)
    for k in range(1,count):
        t=k/count
        # Invert the motion fields around a shared intermediate time
        a=xy-t*sample(fwd,xy+t*back)
        b=xy-(1-t)*sample(back,xy+(1-t)*fwd)
        yield cv.addWeighted(sample(A,a),1-t,sample(B,b),t,0)

@lru_cache(maxsize=5)
def lens(h,w):
    x,y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h))
    return np.repeat((1-.038*(x**2+y**2)**1.5).astype('f')[:,:,None],3,axis=2)

def finish(img):
    h,w=img.shape[:2]
    # Warm shoulder, gentle halation and very slight edge fall-off
    small=cv.resize(img,(w//8,h//8),interpolation=cv.INTER_AREA)
    glow=cv.resize(cv.GaussianBlur(cv.subtract(small,(205,205,205,0)),(0,0),2.6),(w,h))
    out=cv.addWeighted(img,1.043,glow,.095,-7)
    return cv.multiply(out,lens(h,w),dtype=cv.CV_8U)

def conform(shot):
    n=lengths[shot]
    files=sorted(Path('work','weave' if shot=='silk' else shot).glob('frame*.jpg'))
    if shot=='water':files=sorted(Path('work/liquid').glob('frame*.jpg'))+files
    frames={int(p.stem[5:]):p for p in files}
    start=0
    if shot=='water':start=min(int(p.stem[5:]) for p in Path('work/water').glob('frame*.jpg'))
    if not frames or 0 not in frames or max(frames)<n-8:raise ValueError(f'Incomplete shot {shot}')
    frames[n]=frames[0] if shot in loop else frames[max(frames)]
    keys=sorted(frames)
    img=load(frames[keys[0]])
    for i,j in zip(keys,keys[1:]):
        if shot=='water' and j<start:continue
        if shot=='water' and i<start:img=load(frames[i])
        nxt=load(frames[j])
        assert j-i<=8, f'Missing plate in {shot} at {i}'
        dest=plates/shot
        write(dest/f'{i}.jpg',finish(img))
        for index,im in enumerate(between(img,nxt,j-i),1):
            write(dest/f'{i+index}.jpg',finish(im))
        img=nxt
        if i%20==0:print(shot,i,flush=True)
    if shot in loop:
        for i in range(start):
            src=plates/'liquid'/f'{i}.jpg'
            dst=plates/shot/f'{i}.jpg'
            if not dst.exists():os.link(src,dst)
        out=media/('liquid.mp4' if shot=='water' else f'{shot}.mp4')
        subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','24','-i',f'{plates/shot}/%d.jpg','-frames:v',str(n),'-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','4','-preset','medium','-crf','17','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',str(out)],check=True)

def gallery(name):
    x=finish(load(delivery/f'{name}.jpg'))
    write(media/f'{name}.jpg',cv.resize(x,(2240,1260),interpolation=cv.INTER_AREA),92)
    if name=='hero':write(plates/'hero.jpg',x,98)

for name in sys.argv[1:]:
    if name.startswith('still-'):gallery(name[6:])
    else:conform(name)
