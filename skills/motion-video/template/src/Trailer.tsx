import type React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import { Film } from './Film';
import { FPS, TRAILER } from './timeline';

// Plays chosen moments of the film itself, picture and sound, so what the user approves is what the film will be.
export const Trailer: React.FC = () => {
	let at = 0;
	return (
		<AbsoluteFill>
			{TRAILER.map(({ from, seconds }) => {
				const start = Math.round(at * FPS);
				at += seconds;
				return (
					<Sequence key={start} from={start} durationInFrames={Math.round(at * FPS) - start}>
						<Sequence from={-Math.round(from * FPS)}>
							<Film />
						</Sequence>
					</Sequence>
				);
			})}
		</AbsoluteFill>
	);
};
