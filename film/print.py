"""Finish the native 60 fps Cycles negative and prepare the gallery assets."""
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
lengths=dict(light=330,silk=420,liquid=480,glass=480,reveal=635,bottle=300,water=480)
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

def expose(current,neighbor):
    """Approximate a 180 degree shutter with five taps on the current plate.
    Estimate screen velocity at half resolution. No neighboring pixels are
    composited and no intermediate frames are generated.
    """
    h,w=current.shape[:2]
    def gray(im):
        return cv.resize(cv.cvtColor(im,cv.COLOR_BGR2GRAY),(w//2,h//2),interpolation=cv.INTER_AREA)
    estimator=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
    velocity=estimator.calc(gray(current),gray(neighbor),None)
    np.clip(velocity,-24,24,out=velocity)
    offset=cv.resize(velocity,(w,h))*.20
    xy=grid(h,w)
    total=current.astype(np.uint16)
    for k in (-2,-1,1,2):
        total+=cv.remap(current,xy+offset*k,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT101)
    return cv.convertScaleAbs(total,alpha=.2)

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
    dest=plates/shot
    dest.mkdir(exist_ok=True,parents=True)
    def frame(i):
        source='liquid' if shot=='water' and i<325 else shot
        im=load(Path('work','negative',source,f'frame{i:04d}.jpg'))
        assert im.shape==(1080,1920,3), (shot,i,im.shape)
        return im
    start=325 if shot=='water' else 0
    for i in range(start):
        src=plates/'liquid'/f'{i}.jpg'
        dst=dest/f'{i}.jpg'
        if dst.exists():dst.unlink()
        os.link(src,dst)
    current=frame(start)
    for i in range(start,n):
        if i+1<n:nxt=frame(i+1)
        elif shot in loop:nxt=frame(0)
        else:nxt=frame(i-1)
        write(dest/f'{i}.jpg',finish(expose(current,nxt)))
        current=nxt
        if i%60==0:print(shot,i,flush=True)
    if shot in loop:
        out=media/('liquid.mp4' if shot=='water' else f'{shot}.mp4')
        subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','60','-i',f'{plates/shot}/%d.jpg','-frames:v',str(n),'-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-fps_mode','cfr','-threads','4','-preset','medium','-crf','17','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',str(out)],check=True)

def gallery(name):
    x=finish(load(delivery/f'{name}.jpg'))
    write(media/f'{name}.jpg',cv.resize(x,(2240,1260),interpolation=cv.INTER_AREA),92)
    if name=='hero':write(plates/'hero.jpg',x,98)

for name in sys.argv[1:]:
    if name.startswith('still-'):gallery(name[6:])
    else:conform(name)
