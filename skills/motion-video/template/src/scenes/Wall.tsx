import type React from 'react';
import { AbsoluteFill } from 'remotion';
import { Backdrop, OUT, SERIF, SNAP, lerp, ramp, useLayout, useT, zoom } from '../kit';
import { BRAND, beat, scene } from '../timeline';
import { APP, DemoApp } from './DemoApp';

// Every screen at once, zooming out, while one word swaps on the beat.
export const WALL = [
	{ word: 'Fast.', at: beat('wall', 2) },
	{ word: 'Private.', at: beat('wall', 4) },
	{ word: 'Yours.', at: beat('wall', 6) },
];

export const Wall: React.FC = () => {
	const t = useT();
	const { w, h, u, tall } = useLayout();
	const { start, end } = scene('wall');
	const pull = ramp(t, start - 0.05, start + 2.4, OUT);
	const dim = ramp(t, start + 0.3, start + 0.9);
	const leave = ramp(t, end - 0.7, end - 0.4, SNAP);
	const cols = tall ? 3 : 5;
	const tile = 400 * u;
	const k = tile / APP.w;
	const now = [...WALL].reverse().find((x) => t >= x.at);
	const inn = now ? ramp(t, now.at, now.at + 0.28, OUT) : 0;
	return (
		<AbsoluteFill>
			<Backdrop t={t} />
			<AbsoluteFill style={{ opacity: (1 - leave) * lerp(1, 0.28, dim), transform: `scale(${zoom(2.8, 0.98, pull)}) rotate(${lerp(-4, 0, pull)}deg)` }}>
				<div style={{ position: 'absolute', left: w / 2, top: h / 2, transform: 'translate(-50%, -50%)', display: 'grid', gridTemplateColumns: `repeat(${cols}, ${tile}px)`, gap: 22 * u }}>
					{Array.from({ length: cols * (tall ? 8 : 5) }, (_, i) => (
						<div key={i} style={{ position: 'relative', height: APP.h * k, borderRadius: 12 * u, overflow: 'hidden', boxShadow: '0 0 0 1px rgba(255,255,255,.08)' }}>
							<div style={{ position: 'absolute', width: APP.w, height: APP.h, transform: `scale(${k})`, transformOrigin: '0 0' }}><DemoApp t={t} view={i * 3 + 1} /></div>
						</div>
					))}
				</div>
			</AbsoluteFill>
			{now ? (
				<AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', opacity: 1 - leave }}>
					<div style={{ position: 'relative', fontFamily: SERIF, fontStyle: 'italic', fontSize: 180 * u, letterSpacing: '-0.03em', color: BRAND.ink }}>
						<div style={{ position: 'absolute', inset: '4% -0.18em', borderRadius: 26 * u, background: now === WALL[WALL.length - 1] ? BRAND.accentDeep : `${BRAND.accent}33`, transform: `scaleX(${lerp(0.7, 1, inn)})`, opacity: inn }} />
						<div style={{ position: 'relative', opacity: inn, filter: `blur(${(1 - inn) * 10}px)`, transform: `translateY(${(1 - inn) * 34}px)` }}>{now.word}</div>
					</div>
				</AbsoluteFill>
			) : null}
		</AbsoluteFill>
	);
};
