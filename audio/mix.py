"""Rebuild the 38-second ESSENCE stereo mix with Python and FFmpeg."""

from array import array
from math import exp
from pathlib import Path
from random import Random
from subprocess import run

HERE = Path(__file__).resolve().parent
RATE = 48_000
LENGTH = 38


def room():
    """Decorrelated stereo reflections, 24 ms pre-delay, 2.4 s decay."""
    rng = Random(2603)
    samples = array("f")
    for frame in range(3 * RATE):
        t = max(0, frame / RATE - 0.024)
        gain = 0.019 * (1 - exp(-t / 0.012)) * exp(-t * 6.91 / 2.4)
        samples.extend((gain * rng.uniform(-1, 1), gain * rng.uniform(-1, 1)))
    return samples.tobytes()


def ride(points):
    """Raised cosine gain rides between adjacent dB marks, evaluated every 5 ms."""
    db = str(points[0][1])
    for (a, v), (b, w) in zip(points, points[1:]):
        if v != w:
            db += f"+({(w-v)/2})*(1-cos(PI*clip((t-{a})/{b-a},0,1)))"
    return f"asetnsamples=n=240:p=0,volume='pow(10,({db})/20)':eval=frame"


def mix():
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "pipe:0"]
    stems = ("score", "air", "silk", "water", "glass")
    for stem in stems:
        args += ["-i", f"stems/{stem}.flac"]

    graph = []
    levels = [(0, 14), (3.4, 17), (5.8, 10), (9.5, 6), (11.1, 2.5), (17.9, 2.5),
              (20.1, 16), (22.5, 16), (24.95, -2), (29.6, -2), (32, 4), (36, 6)]
    graph.append(f"[1:a]aformat=sample_fmts=fltp,highpass=f=28,{ride(levels)}[music]")
    cues = []

    def cue(source, edit, start, rate, db, fades, pan=0, reverse=False,
            highpass=70, lowpass=11000):
        """Trim a stem, varispeed, filter, fade, balance and place in film time."""
        a, b = edit
        length = (b-a)/rate
        chain = [f"atrim=start={a}:end={b}", "asetpts=PTS-STARTPTS",
                 "aformat=sample_fmts=fltp:channel_layouts=stereo"]
        if reverse:
            chain.append("areverse")
        chain += [f"asetrate={round(RATE*rate)}", f"aresample={RATE}",
                  f"highpass=f={highpass}", f"lowpass=f={lowpass}",
                  f"afade=t=in:d={fades[0]}:curve=hsin",
                  f"afade=t=out:st={length-fades[1]}:d={fades[1]}:curve=hsin",
                  f"volume={db}dB", f"pan=stereo|c0={1-pan}*c0|c1={1+pan}*c1",
                  f"adelay={round(start * RATE)}S:all=1"]
        label = f"[cue{len(cues)}]"
        graph.append(f"[{stems.index(source)+1}:a]" + ",".join(chain) + label)
        cues.append(label)

    # A gust begins in the light and emerges as a close fold moving left to right.
    cue("air", (1.4, 10.8), 0.0, 0.93, 26, (1.6, 4.7), -.12, highpass=78)
    cue("silk", (2.12, 3.32), 3.83, .48, 20, (.62, .55), -.22, lowpass=6200)
    cue("silk", (4.11, 5.0), 5.73, .55, 20, (.44, .44), .16, reverse=True)
    cue("silk", (5.16, 6.38), 7.24, .38, 18, (.8, .75), .2, lowpass=5100)
    cue("air", (4.3, 10.9), 7, 1.3, 25, (2.51, 2.5), .18, reverse=True)
    # Only the rounded water attacks are used. The return through the droplet
    # anticipates the first glass ring, sharing its room and stereo position.
    cue("water", (7.4, 8.3), 10.77, .70, -14, (.05, .6), -.25, lowpass=4700)
    cue("water", (.19, .9), 13.12, .53, -16, (.07, .5), .31, lowpass=4800)
    cue("water", (7.4, 8.4), 16.97, .43, -15, (.16, 1.4), .08, lowpass=3600)
    cue("air", (1.7, 10.9), 13.4, 1.2, 27, (2, 3.4), highpass=48)
    # The glass rings around 2085 Hz. Slow it to D6 and A5 to line up with
    # harmonics in the score and extend the ringing sustain.
    cue("glass", (.42, 2.6), 14.19, .5635, -6, (1, .2), -.1, reverse=True)
    cue("glass", (.32, 3.0), 17.86, .5635, -2, (.08, 1.5), .1)
    cue("glass", (.48, 2.8), 19.77, .422, -5, (.55, 1.5), -.15, reverse=True)
    # Last breath and satin sweep. The final piano is left exposed.
    cue("air", (2.2, 10.92), 20.25, .92, 26, (1.7, 4.2), .17, highpass=72)
    cue("silk", (9.84, 11.46), 22.8, .49, 15, (.93, .86), -.15, lowpass=4200)
    cue("silk", (2.13, 3.30), 25.85, .36, 19, (1.2, 1), .15, reverse=True, lowpass=4200)
    cue("air", (3.3, 10.92), 27.1, .8, 24, (2.8, 5.1), -.1, reverse=True)

    graph += [
        "".join(cues) + f"amix=inputs={len(cues)}:normalize=0,"
        f"apad=whole_dur={LENGTH},asplit[dry][send]",
        "[send]highpass=f=150,lowpass=f=5300[diffuse]",
        "[diffuse][0:a]afir=irnorm=-1:wet=0.56[room]",
        "[music][dry][room]amix=inputs=3:duration=first:normalize=0,"
        f"atrim=duration={LENGTH},afade=t=in:d=0.08,"
        # Preserve centre detail when the stereo field collapses on a phone.
        "pan=stereo|c0=.865*c0+.135*c1|c1=.865*c1+.135*c0,"
        "volume=2dB,afade=t=out:st=36:d=2:curve=hsin[out]",
    ]
    run(args + ["-filter_complex", ";".join(graph), "-map", "[out]",
                "-ar", str(RATE), "-c:a", "pcm_s24le", "mix.wav"],
        cwd=HERE, input=room(), check=True)
    run(["ffmpeg", "-v", "error", "-y", "-i", "mix.wav",
         "-c:a", "libmp3lame", "-q:a", "2", "mix.mp3"], cwd=HERE, check=True)


if __name__ == "__main__":
    mix()
