import type React from 'react';
import { AbsoluteFill } from 'remotion';
import { BOUNCE, Backdrop, MONO, OUT, SANS, SERIF, ramp, sp, useLayout, useT } from '../kit';
import { BRAND, scene } from '../timeline';

// The end card holds still: name, one line, one address, on screen for at least three seconds.
export const END = { mark: scene('end').start, url: scene('end').start + 1 };

export const End: React.FC = () => {
	const t = useT();
	const { u } = useLayout();
	const mark = sp(t, END.mark - 0.05, BOUNCE);
	const draw = ramp(t, END.mark + 0.05, END.mark + 0.5, OUT);
	const name = ramp(t, END.mark + 0.25, END.mark + 0.8, OUT);
	const url = ramp(t, END.url, END.url + 0.4, OUT);
	return (
		<AbsoluteFill>
			<Backdrop t={t} />
			<AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}>
				{/* a placeholder mark: swap in the product's real logo */}
				<svg width={150 * u} height={150 * u} viewBox='0 0 32 32' style={{ transform: `scale(${mark})` }}>
					<rect width='32' height='32' rx='9' fill={BRAND.ink} />
					<path d='M9 17.5 14 22 23.5 10.5' pathLength={1} strokeDasharray='1' strokeDashoffset={1 - draw} fill='none' stroke={BRAND.accentDeep} strokeWidth='3' strokeLinecap='round' strokeLinejoin='round' />
				</svg>
				<div style={{ marginTop: 34 * u, fontFamily: SERIF, fontSize: 140 * u, lineHeight: 1.05, letterSpacing: '-0.03em', color: BRAND.ink, opacity: name, filter: `blur(${(1 - name) * 12}px)` }}>{BRAND.name}</div>
				<div style={{ marginTop: 16 * u, font: `400 ${36 * u}px ${SANS}`, color: BRAND.muted, opacity: name }}>{BRAND.tagline}</div>
				<div style={{ marginTop: 56 * u, font: `500 ${40 * u}px ${MONO}`, color: BRAND.ink, opacity: url, transform: `translateY(${(1 - url) * 16}px)` }}>{BRAND.url}</div>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};
