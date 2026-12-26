"""Decode entire exports, check cadence, produce chronological inspection sheets."""
import cv2 as cv
import sys
import numpy as np
from pathlib import Path
out=Path('work/review')
out.mkdir(exist_ok=True,parents=True)
cv.setNumThreads(2)

for filename in sys.argv[1:]:
    name=Path(filename).stem
    cap=cv.VideoCapture(filename)
    rate=cap.get(cv.CAP_PROP_FPS)
    assert round(rate,3)==60, (filename,rate)
    frames=[]
    while True:
        valid,frame=cap.read()
        if not valid:break
        assert frame.shape[:2]==(1080,1920), frame.shape
        frames.append(cv.resize(frame,(240,135),interpolation=cv.INTER_AREA))
    cap.release()
    total=len(frames)
    expected={'silk':420,'liquid':480,'bottle':300}.get(name,2280)
    assert total==expected,(filename,total)
    delta=np.array([cv.absdiff(f,frames[i-1]).mean() for i,f in enumerate(frames)])
    print(filename,total, 'frames', round(total/rate,2), 'seconds',flush=True)
    print('median step',round(np.median(delta[1:]),3),'boundary',round(delta[0],3),'largest steps',[(int(i),round(float(delta[i]),2)) for i in np.argsort(delta[1:])[::-1][:6]+1])
    if expected!=2280:assert delta[0]<=np.max(delta[1:])*1.15
    else:
        for i in [300,660,1080,1500,1920,2093]:
            print(i, 'local steps',delta[i-3:i+4].round(2))
    for j in range(0,total,48):
        sheet=np.zeros((135*8,240*6,3),np.uint8)
        for k,img in enumerate(frames[j:j+48]):
            x=240*(k%6);y=135*(k//6)
            sheet[y:y+135,x:x+240]=img
        cv.imwrite(str(out/f'{name}-{j:04d}.jpg'),sheet,[cv.IMWRITE_JPEG_QUALITY,90])
