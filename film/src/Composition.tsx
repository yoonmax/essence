import {
  AbsoluteFill,
  Img,
  Interactive,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
  interpolate,
  random,
} from "remotion";
import { Audio } from "@remotion/media";
import { loadFont } from "@remotion/fonts";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import type { TransitionPresentationComponentProps } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";

loadFont({
  family: "Cormorant",
  url: staticFile("CormorantGaramond.ttf"),
  weight: "300 700",
});
const ease = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
  easing: Easing.bezier(0.4, 0, 0.3, 1),
} as const;
const drift = linearTiming({
  durationInFrames: 60,
  easing: Easing.inOut(Easing.sin),
});

function Negative({ shot }: { shot: string }) {
  const f = useCurrentFrame();
  if (shot === "reveal" && f >= 635) return null;
  return (
    <Img
      name={shot}
      src={staticFile("plates/" + shot + "/" + f + ".jpg")}
      style={{ width: "100%", height: "100%" }}
    />
  );
}

// The incoming flutes sharpen inside the expanding droplet. The projected
// rim moves from about a quarter-frame radius to outside the lens.
function ThroughWater({
  children,
  presentationDirection,
  presentationProgress: p,
}: TransitionPresentationComponentProps<Record<string, never>>) {
  if (presentationDirection === "exiting" || p >= 1) return <>{children}</>;
  const center = 54 - 4 * p;
  const radius = interpolate(p, [0, 0.36, 0.63, 1], [14, 36, 64, 126]);
  return (
    <AbsoluteFill
      style={{
        maskImage: `radial-gradient(circle farthest-corner at ${center}% 50%, #000 ${Math.max(0, radius - 20)}%, transparent ${radius}% )`,
        opacity: interpolate(p, [0, 0.26, 0.7, 1], [0, 0.32, 0.94, 1]),
      }}
    >
      <AbsoluteFill
        style={{
          scale: 1 + 0.16 * (1 - p),
          filter: `blur(${15 * (1 - p) ** 2}px)`,
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
}

function Light() {
  const f = useCurrentFrame();
  const p = f / 330;
  return (
    <AbsoluteFill>
      <Negative shot="light" />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(145deg,#321604bd,transparent 58%,#43180742)",
          mixBlendMode: "multiply",
          opacity: 1 - p,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: "-60%",
          rotate: "-32deg",
          translate: -6 + 11 * p + "% " + (6 - 20 * p) + "%",
          background:
            "linear-gradient(180deg,transparent 39%, #ffebbd14 44%, #fffce9a8 49%, #ffd49020 50%, #fff9db99 50.6%,transparent 55%)",
          mixBlendMode: "screen",
          filter: "blur(18px)",
          opacity: interpolate(f, [0, 160, 315], [0.18, 0.92, 0], ease),
        }}
      />
      {Array.from({ length: 64 }, (_, i) => {
        const x = random("a" + i) * 2000;
        const y = random("b" + i) * 1200;
        const d = 1.1 + Math.pow(random("d" + i), 4) * 9;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x - 65 + 115 * p,
              top: y - 122 * p + 13 * Math.cos(i + p * 5),
              width: d,
              height: d,
              borderRadius: "50%",
              background: "#fff8ca",
              filter: "blur(" + d * 0.31 + "px)",
              opacity:
                Math.sin(p * Math.PI) * (0.47 + 0.43 * Math.cos(i + p * 7)),
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
}

function Signature({ poster = false }: { poster?: boolean }) {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const frame = poster ? 5 * fps : f;
  return (
    <div
      style={{
        position: "absolute",
        left: 125,
        width: 890,
        top: 425,
        textAlign: "center",
        color: "#321c14",
        fontFamily: "Cormorant",
      }}
    >
      <Interactive.Div
        name="Wordmark"
        style={{
          fontSize: 144,
          lineHeight: 1.04,
          fontWeight: 400,
          letterSpacing: interpolate(frame, [0, 3 * fps], [13, 21], ease),
          opacity: interpolate(frame, [0, 1.8 * fps], [0, 1], ease),
          translate: interpolate(
            frame,
            [0, 2.4 * fps],
            ["10px 12px", "10px 0px"],
            ease,
          ),
        }}
      >
        ESSENCE
      </Interactive.Div>
      <Interactive.Div
        name="Final line"
        style={{
          fontSize: 47,
          fontWeight: 400,
          letterSpacing: 1,
          marginTop: 28,
          opacity: interpolate(frame, [fps, 2.8 * fps], [0, 1], ease),
          translate: interpolate(
            frame,
            [fps, 3 * fps],
            ["0px 10px", "0px 0px"],
            ease,
          ),
        }}
      >
        The intangible, made tangible.
      </Interactive.Div>
    </div>
  );
}

function Settle() {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Negative shot="reveal" />
      <AbsoluteFill
        style={{ opacity: interpolate(frame, [592, 635], [0, 1], ease) }}
      >
        <Img
          name="Alabaster"
          src={staticFile("plates/hero.jpg")}
          style={{ width: "100%" }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
}

function Shutter() {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill
      style={{
        background: "#160b07",
        opacity: interpolate(frame, [0, 68, 2230, 2279], [0.88, 0, 0, 1], ease),
      }}
    />
  );
}

export function Poster() {
  return (
    <AbsoluteFill>
      <Img
        name="Still"
        src={staticFile("plates/hero.jpg")}
        style={{ width: "100%" }}
      />
      <Signature poster />
    </AbsoluteFill>
  );
}

export function Essence() {
  return (
    <AbsoluteFill style={{ background: "#f7e4c9" }}>
      <TransitionSeries name="Refractions">
        <TransitionSeries.Sequence name="I · Light" durationInFrames={330}>
          <Light />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={drift} />
        <TransitionSeries.Sequence name="II · Silk" durationInFrames={420}>
          <Negative shot="silk" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={drift} />
        <TransitionSeries.Sequence
          name="III · Suspension"
          durationInFrames={480}
        >
          <Negative shot="liquid" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition
          presentation={{ component: ThroughWater, props: {} }}
          timing={drift}
        />
        <TransitionSeries.Sequence name="IV · Glass" durationInFrames={480}>
          <Negative shot="glass" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={drift} />
        <TransitionSeries.Sequence
          name="V · Reveal and VI · Stillness"
          durationInFrames={810}
        >
          <Settle />
        </TransitionSeries.Sequence>
      </TransitionSeries>
      <Sequence name="VI · Signature" from={1920} durationInFrames={360}>
        <Signature />
      </Sequence>
      <Shutter />
      <Audio name="Score and Foley" src={staticFile("mix.wav")} />
    </AbsoluteFill>
  );
}
