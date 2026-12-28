// Plays clips recorded from the real app (capture/, then capture/frames_to_video.py) and maps their logs to film time:
// the drawn pointer is where the real one was, and every recorded key and click gives one sound at its own frame.
import type React from 'react';
import { OffthreadVideo, Sequence, staticFile } from 'remotion';
import type { Cam, Point } from './kit';
import { smooth } from './kit';
import { FPS, scene, type SceneId } from './timeline';

export type Clip = {
	duration: number;
	pointer: { t: number; x: number; y: number; down: boolean }[];
	keys: { t: number; key: string }[];
	clicks: { t: number; x: number; y: number; w: number; h: number; label: string }[];
	marks: Record<string, { x: number; y: number; w: number; h: number }>;
	changes?: number[];
};
/** A piece of a clip: shown from film second `at` for `len` seconds, starting at clip second `from`, played at `rate`. */
export type Seg = { at: number; len: number; from: number; rate: number };

/** Clips are 120 fps, so at 60 fps only rates in steps of 0.5 advance a whole number of clip frames; others judder. */
const checked = (rate: number) => {
	if ((rate * 120) % FPS !== 0) throw new Error(`rate ${rate} does not advance whole clip frames at ${FPS} fps`);
	return rate;
};
export const clipTime = (segs: Seg[], t: number) => {
	const s = [...segs].reverse().find((x) => t >= x.at) ?? segs[0];
	return s.from + Math.max(0, Math.min(t - s.at, s.len)) * s.rate;
};
/** Film second at which a clip second is on screen, or null if it was cut. */
export const filmTime = (segs: Seg[], ct: number) => {
	const s = segs.find((x) => ct >= x.from && ct < x.from + x.len * x.rate);
	return s ? s.at + (ct - s.from) / s.rate : null;
};
export const pointerAt = (clip: Clip, ct: number): Point => {
	const log = clip.pointer;
	const i = log.findIndex((p) => p.t >= ct);
	if (i === 0) return log[0];
	if (i === -1) return log[log.length - 1];
	const a = log[i - 1];
	const b = log[i];
	const k = (ct - a.t) / Math.max(1e-6, b.t - a.t);
	return { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k };
};
/** The film seconds of every key and press a clip shows. Feed these to Sound.tsx and to <Cursor clicks>. */
export const liveEvents = (segs: Seg[], clip: Clip) => {
	const shown = (ct: number) => filmTime(segs, ct);
	const keep = (x: number | null): x is number => x !== null;
	return {
		keys: clip.keys.map((k) => ({ key: k.key, at: shown(k.t) })).filter((k): k is { key: string; at: number } => k.at !== null),
		downs: clip.pointer.filter((p, i) => p.down && !clip.pointer[i - 1]?.down).map((p) => shown(p.t)).filter(keep),
	};
};
/** A camera that leans toward the recorded pointer, with pan and zoom both smoothed on the frame grid. */
export const followCam = (t: number, segs: Seg[], clip: Clip, zoomAt: (clipSecond: number) => number, toWorld: (p: Point) => Point, rest: Point, pull = 0.7): Cam => {
	const at = (x: number) => toWorld(pointerAt(clip, clipTime(segs, x)));
	const s = smooth(t, (x) => zoomAt(clipTime(segs, x)), 0.24);
	const k = Math.min(1, Math.max(0, (s - 1) / 0.45)) * pull;
	return { s, x: rest.x + (smooth(t, (x) => at(x).x) - rest.x) * k, y: rest.y + (smooth(t, (x) => at(x).y) - rest.y) * k };
};
export const Live: React.FC<{ id: SceneId; src: string; segs: Seg[]; w: number; h: number }> = ({ id, src, segs, w, h }) => (
	<>
		{segs.map((s) => (
			<Sequence key={s.at} from={Math.round((s.at - scene(id).start) * FPS)} durationInFrames={Math.max(1, Math.round(s.len * FPS))} layout='none'>
				<OffthreadVideo muted src={staticFile(src)} startFrom={Math.round(s.from * FPS)} playbackRate={checked(s.rate)} style={{ position: 'absolute', width: w, height: h }} />
			</Sequence>
		))}
	</>
);
