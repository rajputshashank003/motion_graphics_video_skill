// A stand-in product UI, so the starter renders before any real material exists. Replace it: with <Live> clips recorded
// from the real app (best), with real screenshots, or with the project's own components.
import type React from 'react';
import { MONO, OUT, SANS, Typed, ramp } from '../kit';
import { BRAND, type Typing } from '../timeline';

export const APP = { w: 1360, h: 820 };
/** Boxes in the app's own px: the camera, the pointer and the highlight all aim at these. */
export const BOX = {
	ask: { x: 340, y: 660, w: 940, h: 84 },
	send: { x: 1212, y: 676, w: 52, h: 52 },
	answer: { x: 340, y: 170, w: 940, h: 330 },
};
const NAV = ['Home', 'Notes', 'Files', 'Calendar', 'Settings'];
const line = 'rgba(255,255,255,.08)';

export const DemoApp: React.FC<{ t: number; ask?: Typing; sentAt?: number; answerAt?: number; view?: number }> = ({ t, ask, sentAt = Infinity, answerAt = Infinity, view = 0 }) => {
	const sent = t >= sentAt;
	const thinking = sent && t < answerAt;
	const press = ramp(t, sentAt, sentAt + 0.08) - ramp(t, sentAt + 0.08, sentAt + 0.25);
	const answer = ['Three things need you today:', '1.  Approve the launch copy before noon.', '2.  Reply to the design review.', '3.  Move the demo to Thursday.'];
	return (
		<div style={{ position: 'absolute', inset: 0, background: '#111115', color: BRAND.ink, fontFamily: SANS }}>
			<div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 250, borderRight: `1px solid ${line}`, padding: 22, boxSizing: 'border-box' }}>
				<div style={{ fontWeight: 600, fontSize: 19, marginBottom: 26 }}>{BRAND.name}</div>
				{NAV.map((n, i) => (
					<div key={n} style={{ padding: '11px 14px', borderRadius: 10, fontSize: 16, marginBottom: 4, color: i === view % NAV.length ? BRAND.ink : BRAND.muted, background: i === view % NAV.length ? 'rgba(255,255,255,.07)' : undefined }}>{n}</div>
				))}
			</div>
			{ask ? (
				<>
					<div style={{ position: 'absolute', left: 340, top: 70, fontSize: 30, fontWeight: 600, letterSpacing: '-0.02em' }}>Good morning</div>
					{sent ? <div style={{ position: 'absolute', right: 80, top: 126, padding: '12px 20px', borderRadius: 18, background: BRAND.accentDeep, fontSize: 18, opacity: ramp(t, sentAt, sentAt + 0.2), transform: `translateY(${(1 - ramp(t, sentAt, sentAt + 0.35, OUT)) * 30}px)` }}>{ask.text}</div> : null}
					{thinking ? <div style={{ position: 'absolute', left: 340, top: 214, color: BRAND.muted, fontSize: 18 }}>{['·', '··', '···'][Math.floor(t * 6) % 3]}</div> : null}
					<div style={{ position: 'absolute', left: BOX.answer.x, top: BOX.answer.y + 40, width: BOX.answer.w }}>
						{answer.map((a, i) => {
							const k = ramp(t, answerAt + i * 0.14, answerAt + i * 0.14 + 0.4, OUT);
							return <div key={a} style={{ fontSize: i ? 20 : 22, fontWeight: i ? 400 : 600, marginBottom: 16, opacity: k, transform: `translateY(${(1 - k) * 14}px)` }}>{a}</div>;
						})}
						<div style={{ display: 'flex', gap: 10, marginTop: 24, opacity: ramp(t, answerAt + 0.7, answerAt + 1) }}>
							{['Launch plan.md', 'Design review', 'Calendar'].map((s) => (
								<span key={s} style={{ padding: '8px 14px', borderRadius: 99, border: `1px solid ${line}`, font: `400 14px ${MONO}`, color: BRAND.muted }}>{s}</span>
							))}
						</div>
					</div>
					<div style={{ position: 'absolute', left: BOX.ask.x, top: BOX.ask.y, width: BOX.ask.w, height: BOX.ask.h, borderRadius: 24, border: '1px solid rgba(255,255,255,.14)', background: '#1a1a20', display: 'flex', alignItems: 'center', padding: '0 28px', boxSizing: 'border-box', fontSize: 22 }}>
						{sent || t < ask.start ? <span style={{ color: BRAND.muted }}>Ask anything</span> : <Typed t={t} typing={ask} />}
					</div>
					<div style={{ position: 'absolute', left: BOX.send.x, top: BOX.send.y, width: BOX.send.w, height: BOX.send.h, borderRadius: '50%', background: BRAND.accent, display: 'grid', placeItems: 'center', transform: `scale(${1 - 0.14 * press})` }}>
						<svg width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='#0a0a0d' strokeWidth='2.6' strokeLinecap='round' strokeLinejoin='round'><path d='m5 12 7-7 7 7M12 19V5' /></svg>
					</div>
				</>
			) : (
				<div style={{ position: 'absolute', left: 300, right: 50, top: 60 }}>
					<div style={{ fontSize: 34, fontWeight: 600, marginBottom: 28 }}>{NAV[view % NAV.length]}</div>
					<div style={{ display: 'grid', gridTemplateColumns: view % 2 ? '1fr' : '1fr 1fr 1fr', gap: 18 }}>
						{Array.from({ length: view % 2 ? 6 : 9 }, (_, i) => (
							<div key={i} style={{ height: view % 2 ? 84 : 186, borderRadius: 16, border: `1px solid ${line}`, background: `linear-gradient(135deg, rgba(255,255,255,.07), rgba(255,255,255,.02))`, padding: 20, boxSizing: 'border-box' }}>
								<div style={{ width: `${40 + ((i * 17 + view * 11) % 40)}%`, height: 12, borderRadius: 6, background: i % 4 === view % 4 ? BRAND.accent : 'rgba(255,255,255,.28)' }} />
								<div style={{ width: `${55 + ((i * 23) % 35)}%`, height: 9, borderRadius: 6, marginTop: 14, background: 'rgba(255,255,255,.12)' }} />
							</div>
						))}
					</div>
				</div>
			)}
		</div>
	);
};
