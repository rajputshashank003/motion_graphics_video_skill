import { Composition } from 'remotion';
import { Film } from './Film';
import { DURATION_S, FPS, TRAILER_S } from './timeline';
import { Trailer } from './Trailer';

// One film, two shapes: every scene reads its size from useLayout(). Render 4K with --scale=2.
const frames = Math.round(DURATION_S * FPS);
export const RemotionRoot = () => (
	<>
		<Composition id='Film' component={Film} durationInFrames={frames} fps={FPS} width={1920} height={1080} />
		<Composition id='FilmVertical' component={Film} durationInFrames={frames} fps={FPS} width={1080} height={1920} />
		<Composition id='Trailer' component={Trailer} durationInFrames={Math.round(TRAILER_S * FPS)} fps={FPS} width={1920} height={1080} />
		<Composition id='TrailerVertical' component={Trailer} durationInFrames={Math.round(TRAILER_S * FPS)} fps={FPS} width={1080} height={1920} />
	</>
);
