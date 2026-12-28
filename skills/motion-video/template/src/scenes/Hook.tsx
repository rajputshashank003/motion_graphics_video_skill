import type React from 'react';
import { AbsoluteFill } from 'remotion';
import { Backdrop, MONO, Typed, Words, ramp, useLayout, useT } from '../kit';
import { BRAND, beat, scene, typedEnd, typing } from '../timeline';

// The problem, in one typed line, then the turn. Exports its moments so Sound.tsx plays on exactly these.
const line = typing('where did I put that file', beat('hook', 1), 8);
export const HOOK = { line, enter: typedEnd(line) + 0.1, turn: beat('hook', 5) };

export const Hook: React.FC = () => {
	const t = useT();
	const { u } = useLayout();
	const away = ramp(t, HOOK.turn - 0.2, HOOK.turn);
	return (
		<AbsoluteFill>
			<Backdrop t={t} />
			<AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', opacity: 1 - away, transform: `scale(${1 + 0.05 * ramp(t, 0, HOOK.turn)})` }}>
				<div style={{ width: 920 * u, padding: `${30 * u}px ${40 * u}px`, boxSizing: 'border-box', borderRadius: 28 * u, border: '1px solid rgba(255,255,255,.14)', background: 'rgba(255,255,255,.05)', font: `400 ${48 * u}px ${MONO}`, color: BRAND.ink, whiteSpace: 'pre' }}>
					<Typed t={t} typing={line} />
				</div>
			</AbsoluteFill>
			<AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', padding: 60 * u, textAlign: 'center' }}>
				{t >= HOOK.turn ? <Words t={t} text='Your work lives in twelve tabs.' t0={HOOK.turn} accent={['twelve']} leave={scene('hook').end - 0.6} style={{ fontSize: 112 * u }} /> : null}
			</AbsoluteFill>
		</AbsoluteFill>
	);
};
