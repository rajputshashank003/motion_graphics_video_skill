import type React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import { SceneStart, Vignette } from './kit';
import { Demo } from './scenes/Demo';
import { End } from './scenes/End';
import { Hook } from './scenes/Hook';
import { Reveal } from './scenes/Reveal';
import { Wall } from './scenes/Wall';
import { Sound } from './Sound';
import { BRAND, FPS, SCENES, type SceneId } from './timeline';

const COMPONENTS: Record<SceneId, React.FC> = { hook: Hook, reveal: Reveal, demo: Demo, wall: Wall, end: End };

export const Film: React.FC = () => (
	<AbsoluteFill style={{ background: BRAND.bg, overflow: 'hidden' }}>
		{SCENES.map(({ id, start, end }) => {
			const Scene = COMPONENTS[id];
			if (!Scene) throw new Error(`film.json has a scene "${id}" that Film.tsx doesn't know: add it to COMPONENTS and SceneId`);
			const from = Math.round(start * FPS);
			return (
				<Sequence key={id} name={id} from={from} durationInFrames={Math.round(end * FPS) - from}>
					<SceneStart.Provider value={from / FPS}>
						<Scene />
					</SceneStart.Provider>
				</Sequence>
			);
		})}
		<Vignette />
		<Sound />
	</AbsoluteFill>
);
