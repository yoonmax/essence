# ESSENCE · Sound

A felt piano chord opens the film. The resonance returns in a slower, brighter form when the camera reaches the glass. The final chord lands at 32 seconds and rings into silence.

## Rebuild

From the repository root, run `python3 audio/mix.py`. It reads the five lossless stereo stems in this folder and writes `audio/mix.wav` and `audio/mix.mp3`, replacing earlier exports. It needs Python 3 and FFmpeg with the standard audio filters and libmp3lame. The release was mixed with FFmpeg 9.1. No Python packages, network access or generation service are required for a rebuild.

Place the WAV at the first frame, at unity gain. The mix lasts exactly 38 seconds, or 1,824,000 samples per channel at 48 kHz. The 24-bit PCM master measures −17.3 LUFS integrated and −4.4 dBTP. The MP3 is a listening copy.

## Cue sheet

| Film time | Sound |
| --- | --- |
| 0–5 s | Piano resonance and a draft of air |
| 5–11 s | Cello under overlapping folds of silk, moving across the stereo field |
| 11–18 s | Three droplets with progressively slower attacks |
| 18–25 s | Crystal slowed to bring its ring into tune with the strings |
| 25–32 s | An open chord and a final sweep of fabric |
| 32–38 s | The piano returns and decays |

The script edits the sources, changes playback speed and shapes each cue with separate filters, fades and stereo placement. A common room response gives the close sounds a sense of distance. A 24 ms gap before the reflections keeps the individual attacks clear. Smooth gain changes between phrases preserve the quietest notes on small speakers.

## Source and rights

The Sound plugin generated all five stems specifically for ESSENCE. The files are lossless FLAC copies of the original 48 kHz, 16-bit stereo audio. The project includes the instrumental score (`score.flac`) and four separate effects (`air.flac`, `silk.flac`, `water.flac`, `glass.flac`). The mix script constructs the room response from a fixed random seed. No third-party recordings, sample libraries or recorded impulse responses were imported.

The audio is included as project material under the terms applicable to the generated outputs. No separate stock music or sample license is attached. Publication does not grant a separate license for reuse.
