// All sound. Every cue is a time exported by a scene (or by a recording's own log), never a number typed in by ear.
import type React from 'react';
import { Audio, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { DEMO } from './scenes/Demo';
import { END } from './scenes/End';
import { HOOK } from './scenes/Hook';
import { REVEAL } from './scenes/Reveal';
import { WALL } from './scenes/Wall';
import { DURATION_S, FPS, VOICE, keyTimes, letters, scene, type Typing } from './timeline';

type Cue = [file: string, at: number, volume: number];

// one sound per character, cycling through five slightly different keys; the space bar is lower
const keys = (ty: Typing, text = letters(ty.text)): Cue[] => keyTimes(ty).map((at, i) => [text[i] === ' ' ? 'space' : `key_${((i * 3) % 5) + 1}`, at, 0.32 + ((i * 7) % 5) * 0.02]);

const CUES: Cue[] = [
	...keys(HOOK.line),
	['enter', HOOK.enter, 0.4],
	['tap', HOOK.turn, 0.35],
	['hit', REVEAL.name, 0.42],
	['sparkle', REVEAL.name, 0.24],
	['click', DEMO.focus, 0.45],
	...keys(DEMO.ask),
	['click', DEMO.send, 0.45],
	['send', DEMO.send + 0.03, 0.22],
	['pop', DEMO.answer, 0.3],
	...WALL.map((w): Cue => ['tap', w.at, 0.4]),
	['hit', scene('end').start, 0.4],
	['chime', END.mark + 0.05, 0.3],
	['pop', END.url, 0.2],
];

/** Music dips under speech with 0.2 s ramps and fades out at the end. */
const musicVolume = (frame: number) => {
	const t = frame / FPS;
	const under = Math.max(0, ...VOICE.spans.map(([a, b]) => Math.min(1, Math.max(0, (t - (a - 0.25)) / 0.2), Math.max(0, (b + 0.35 - t) / 0.2))));
	return (0.62 - 0.28 * under) * interpolate(t, [DURATION_S - 0.8, DURATION_S], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
};

export const Sound: React.FC = () => {
	// from the film's own frame, not a volume callback: that one counts from the start of a trailer cut and dips at the wrong words
	const music = musicVolume(useCurrentFrame());
	return (
		<>
			<Audio src={staticFile('music.wav')} volume={music} />
			{VOICE.file ? <Audio src={staticFile(VOICE.file)} /> : null}
			{CUES.map(([file, at, volume], i) => (
				<Sequence key={i} from={Math.max(0, Math.round(at * FPS))} durationInFrames={FPS * 2} layout='none'>
					<Audio src={staticFile(`sfx/${file}.wav`)} volume={volume} />
				</Sequence>
			))}
		</>
	);
};
