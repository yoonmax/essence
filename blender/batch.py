"""Read one job per line in order. Keep Cycles kernels hot across scenes."""
import sys
from pathlib import Path
src=Path(__file__).with_name('essence.py')
jobs=Path(sys.argv[-1])
index=0
while index<len(jobs.read_text().splitlines()):
    line=jobs.read_text().splitlines()[index].split()
    index+=1
    if not line or line[0].startswith('#'):continue
    sys.argv=['blender','--',*line]
    exec(compile(src.read_text(),str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
