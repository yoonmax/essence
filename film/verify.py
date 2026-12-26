"""Check actual video timestamps, stream duration and stereo sync with FFprobe."""
import json
import subprocess
import sys
from fractions import Fraction


def probe(filename,*flags):
    return json.loads(subprocess.check_output([
        'ffprobe','-v','error','-of','json',*flags,filename
    ]))


for path in sys.argv[1:]:
    streams=probe(path,'-show_streams')['streams']
    video,=[s for s in streams if s['codec_type']=='video']
    audio,=[s for s in streams if s['codec_type']=='audio']
    size=(video['width'],video['height'])
    assert size==((3840,2160) if '4K' in path else (1920,1080)),size
    for rate in ('r_frame_rate','avg_frame_rate'):
        assert Fraction(video[rate])==60,(rate,video[rate])
    assert audio['channels']==2 and int(audio['sample_rate'])==48000
    for s in (video,audio):
        assert float(s['start_time'])==0 and abs(float(s['duration'])-38)<.001, s
    frames=probe(path,'-select_streams','v','-show_entries','frame=best_effort_timestamp')['frames']
    assert len(frames)==2280,len(frames)
    timebase=Fraction(video['time_base'])
    for i,frame in enumerate(frames):
        assert frame['best_effort_timestamp']*timebase==Fraction(i,60), (i,frame)
    print(path,size,video['avg_frame_rate'],'fps',len(frames),'frames',video['duration'],'seconds',audio['sample_rate'],'Hz',flush=True)
