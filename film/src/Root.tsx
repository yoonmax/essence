import { Composition, Still } from "remotion";
import { Essence, Poster } from "./Composition";

export const RemotionRoot = () => (
  <>
    <Composition
      id="Essence"
      component={Essence}
      width={1920}
      height={1080}
      durationInFrames={912}
      fps={24}
    />
    <Still id="Poster" component={Poster} width={1920} height={1080} />
  </>
);
