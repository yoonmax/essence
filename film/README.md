# The edit

The composition runs for 912 frames at 24 fps. Each cut has a 24-frame handle centered on its cue. The reveal and end card share one continuous camera move. Remotion adds the light shaft, drifting dust, typography, opening and closing exposure changes and the stereo soundtrack. The scene layers, titles and audio can be edited in Studio. The individual rays, particles, mesh motion and image sequences are computed in code.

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
work/venv/bin/python film/print.py still-hero still-light still-silk still-liquid still-glass still-reveal
cd film
npm run dev
```

## Source structure

- Each line in `blender/jobs.txt` describes a shot, width, sample count, render mode, starting frame and optional stride. Still mode writes a JPEG. The hero setup is saved alongside its still. The scenes batch bakes the five moving shots into editable Blender files with camera and object curves sampled every four frames, plus absolute mesh shape keys every eight frames where applicable. These are compact versions of the procedural motion. The analytic Python rig drives the film renders directly.
- Frame mode skips cached frames. Move the relevant `work/<shot>` directory (use `work/weave` for silk) aside before changing a shot or its settings. Pass `preview` to see five points along a camera path.
- `print.py` interpolates between path-traced samples with bidirectional optical flow, applies a highlight bloom and lens falloff and assembles the three silent loops. The water loop reuses the start of the liquid take and then stays outside the droplet. Silk and bottle motions close over a full period.
- Run the commands in the repository README to encode the commercial and publish the site locally. Remotion has its own [license terms](https://www.remotion.dev/license).
