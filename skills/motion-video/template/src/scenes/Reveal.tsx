import type React from 'react';
import { AbsoluteFill } from 'remotion';
import { Backdrop, OUT, SANS, SERIF, SNAP, lerp, ramp, useLayout, useT } from '../kit';
import { BRAND, beat, scene } from '../timeline';
import { APP, DemoApp } from './DemoApp';

// Screens of the product fly in and orbit its name, then scatter. The name lands one beat after the music stops.
export const REVEAL = { name: beat('reveal', 1), scatter: scene('reveal').end - 0.55 };
const CARDS = 10;

export const Reveal: React.FC = () => {
	const t = useT();
	const { w, h, u, tall } = useLayout();
	const t0 = scene('reveal').start;
	const fly = ramp(t, t0 - 0.1, t0 + 0.9, OUT);
	const scatter = ramp(t, REVEAL.scatter, scene('reveal').end, SNAP);
	const pill = ramp(t, t0 + 0.1, t0 + 0.5, OUT);
	const name = ramp(t, REVEAL.name, REVEAL.name + 0.5, OUT);
	const cards = Array.from({ length: CARDS }, (_, i) => {
		const a = (i / CARDS) * Math.PI * 2 + (t - t0) * 0.2 + 0.4;
		const depth = (Math.sin(a) + 1) / 2; // 0 back, 1 front
		const spread = lerp(2.1, 1, fly) * (1 + 1.6 * scatter);
		return { i, depth, x: w / 2 + Math.cos(a) * w * (tall ? 0.52 : 0.41) * spread, y: h / 2 + Math.sin(a) * h * (tall ? 0.36 : 0.32) * spread };
	});
	const card = ({ i, depth, x, y }: (typeof cards)[number]) => {
		const cw = 340 * u * lerp(0.62, 1.08, depth) * lerp(1.7, 1, fly);
		const k = cw / APP.w;
		return (
			<div key={i} style={{ position: 'absolute', left: x - cw / 2, top: y - (APP.h * k) / 2, width: cw, height: APP.h * k, borderRadius: 14 * u, overflow: 'hidden', opacity: lerp(0.35, 1, depth) * fly * (1 - scatter), filter: `blur(${(1 - fly) * 12 + (1 - depth) * 2}px) brightness(${lerp(0.55, 1, depth)})`, boxShadow: '0 30px 80px rgba(0,0,0,.6), 0 0 0 1px rgba(255,255,255,.1)' }}>
				<div style={{ position: 'absolute', width: APP.w, height: APP.h, transform: `scale(${k})`, transformOrigin: '0 0' }}><DemoApp t={t} view={i} /></div>
			</div>
		);
	};
	return (
		<AbsoluteFill>
			<Backdrop t={t} />
			{cards.filter((c) => c.depth < 0.5).map(card)}
			<AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', textAlign: 'center', gap: 28 * u, opacity: 1 - scatter }}>
				<div style={{ padding: `${10 * u}px ${22 * u}px`, borderRadius: 99, border: `1px solid ${BRAND.accent}66`, background: `${BRAND.accent}1f`, color: BRAND.accent, font: `600 ${24 * u}px ${SANS}`, opacity: pill }}>{BRAND.pill}</div>
				<div style={{ fontFamily: SERIF, fontSize: 138 * u, lineHeight: 1.02, letterSpacing: '-0.03em', color: BRAND.ink, textShadow: '0 10px 60px rgba(0,0,0,.8)' }}>
					<div style={{ opacity: pill, fontSize: '0.55em' }}>Introducing</div>
					<div style={{ opacity: name, filter: `blur(${(1 - name) * 14}px)`, transform: `scale(${lerp(1.08, 1, name)})`, fontStyle: 'italic', color: BRAND.accent }}>{BRAND.name}</div>
				</div>
			</AbsoluteFill>
			{cards.filter((c) => c.depth >= 0.5).map(card)}
		</AbsoluteFill>
	);
};
