import { Composition, Still } from "remotion";
import { Essence, Poster } from "./Composition";

export const RemotionRoot = () => (
  <>
    <Composition
      id="Essence"
      component={Essence}
      width={1920}
      height={1080}
      durationInFrames={2280}
      fps={60}
    />
    <Still id="Poster" component={Poster} width={1920} height={1080} />
  </>
);
