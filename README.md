# ESSENCE

_The intangible, made tangible._

An original, fictional eau de parfum. A single arch appears first in light, then in silk, then in amber. The same line becomes the shoulder of a thick crystal vessel with a fluted edge, a polished stone cap and three fine gold rings.

[Watch or download the campaign](https://github.com/yoonmax/essence/releases/latest)

![ESSENCE](web/public/thumbnail.jpg)

The 38-second master is a 3840 × 2160 composite at 24 fps. Its title, opening light effects and closing hero plate are native UHD. The moving Cycles plates are 1920 × 1080, enlarged during compositing. Their 12 fps source samples are conformed to 24 fps with motion interpolation. The web edition is a 1080p H.264 encode with stereo AAC audio.

## Exhibition

The site is a standalone Vite project. The film is distributed as a release asset. From a fresh checkout, place the web edition at `web/public/essence.mp4` before starting or deploying the site.

```sh
gh release download --repo yoonmax/essence --pattern essence.mp4 --dir web/public
cd web
npm ci
npm run dev
```

Use `npm run build` for the static build. With the film present, run `vercel deploy --prod` from `web/` to publish a production build on your own Vercel project. The deployed media stays on the same origin for inline playback, seeking and looping.

## Production

| Time | Picture | Method |
| --- | --- | --- |
| 00–05 | Light | A narrow source travels across a curved crystal sheet and a field of dust. |
| 05–11 | Silk | A bias-cut mesh carries overlapping traveling folds, with a second layer of weave relief. |
| 11–18 | Suspension | A free surface undulates under amber drops. The camera approaches one bead until its refraction fills the lens. |
| 18–25 | Glass | A macro track follows dew, the meniscus and the three rings down to the inscription. |
| 25–32 | Reveal | A matching camera path continues the pullback. Petals turn behind the bottle and the fabric lifts away. |
| 32–38 | Stillness | The final camera position leaves the stone and glass to the right of the signature. |

[Scene and edit build instructions](film/README.md) · [Sound production and cue sheet](audio/README.md) · [Asset register](ASSETS.md)

Run `bash film/encode.sh` from the repository root after conforming all plates and mixing audio. It makes the master under `deliverables/`, then writes the web film and portfolio image under `web/public/`. The scripts expect a writable checkout and enough space for intermediate frames.

The Blender release includes an editable hero setup and five animated scenes with baked curves and shape keys. The artwork uses analytic, art-directed surface motion and particle trajectories. The Python scripts rebuild the camera, geometry and material state at any source sample. The web viewer reuses the bottle mesh with separate real-time materials and a procedural light rig. Its video and still fallbacks remain available without WebGL.

The musical score and four sound effects are preserved as lossless source stems. The Remotion timeline positions the final stereo mix at frame zero.
