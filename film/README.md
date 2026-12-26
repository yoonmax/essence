# The edit

The composition runs for 2,280 frames at 60 fps. Each cut has a 60-frame overlap centered on its cue. The reveal and end card share one continuous camera move. Remotion adds the light shaft, drifting dust, typography, opening and closing exposure changes and the stereo soundtrack. The scene layers, titles and audio can be edited in Studio. The individual rays, particles, mesh motion and image sequences are computed in code.

## Build from the repository root

Use Blender 5.3 with Cycles, Python 3, FFmpeg with libx264 and libmp3lame, and a recent Node.js with npm. Both JavaScript projects include lockfiles. The default device is Metal on Apple Silicon. Set DEVICE=CPU or a supported Cycles compute backend to override it.

```sh
mkdir -p work deliverables film/public/plates web/public
python3 -m venv work/venv
work/venv/bin/python -m pip install -r film/requirements.txt
npm ci --prefix film
python3 audio/mix.py
cp audio/mix.wav film/public/mix.wav
blender -b --python-exit-code 1 -P blender/essence.py -- test 960 8
blender -b --python-exit-code 1 -P blender/essence.py -- silk 640 4 preview
blender -b --python-exit-code 1 -P blender/essence.py -- export 960 8
blender -b --python-exit-code 1 -P blender/essence.py -- hero 3840 22 still 0
DEVICE=CPU blender -b -t 3 --python-exit-code 1 -P blender/batch.py -- blender/scenes.txt
blender -b -t 7 --python-exit-code 1 -P blender/batch.py -- blender/jobs.txt
work/venv/bin/python film/print.py silk light liquid water glass reveal bottle
work/venv/bin/python film/print.py still-hero still-silk still-liquid still-glass still-reveal
cd film
npm run dev
```

## Source structure

- Each job in `blender/jobs.txt` describes a shot, width, sample count, render mode, starting frame, optional stride and optional exclusive end. The film and loops use a stride of one at 60 fps. The first shot begins at frame zero. The first, second, third and fourth dissolves begin at frames 270, 630, 1050 and 1470. The closing signature starts at frame 1920.
- The scenes batch saves an editable hero setup and five animated Blender files. Camera and object curves are sampled every ten frames. Moving meshes have absolute shape keys every twenty frames. These are compact versions of the procedural motion. The Python rig evaluates every frame independently for the film.
- Frame mode skips cached frames. Move the relevant `work/negative/<shot>` directory aside before changing a shot or its settings. Pass `preview` to see five points along a camera path.
- `print.py` estimates local screen velocity to approximate a 180° shutter with five samples drawn from each individual image. It adds highlight bloom and lens falloff and assembles the three silent 60 fps loops. The water loop reuses the start of the liquid take and then stays outside the droplet. Silk and bottle motions close over a full period.
- Run `bash film/encode.sh` from the repository root to render the UHD composite, thumbnail and web film. The standalone mix is locked to the first Remotion frame. The final mux takes the same lossless mix at sample zero to avoid extra AAC padding. The script runs `film/verify.py` on both movies. It checks every video timestamp with FFprobe, frame counts, dimensions, sound format, start times and durations.
- Run `work/venv/bin/python film/review.py web/public/{essence,bottle,silk,liquid}.mp4` in Bash or Zsh for contact sheets, step sizes and loop boundary checks. See the repository README for the website build. Remotion has its own [license terms](https://www.remotion.dev/license).
