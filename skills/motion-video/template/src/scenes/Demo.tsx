import type React from 'react';
import { AbsoluteFill } from 'remotion';
import { Backdrop, BrowserWindow, Camera, Cursor, SANS, camAt, pathAt, ramp, sp, useLayout, useT, type Cam } from '../kit';
import { BRAND, beat, scene, typedEnd, typing } from '../timeline';
import { APP, BOX, DemoApp } from './DemoApp';

// The product at work: the camera pushes in on what is being used, then pulls back for the answer.
const ask = typing('what needs me today?', beat('demo', 3), 8);
const send = Math.ceil((typedEnd(ask) + 0.4 - scene('demo').start) * 2) / 2 + scene('demo').start;
export const DEMO = { focus: beat('demo', 2), ask, send, answer: send + 0.75 };
const BAR = 40;

export const Demo: React.FC = () => {
	const t = useT();
	const { w, h, u, tall } = useLayout();
	const k = tall ? 0.74 : 1; // the window's size in the frame
	const ox = (w - APP.w * k) / 2;
	const oy = (h - (APP.h + BAR) * k) / 2;
	const at = (x: number, y: number) => ({ x: ox + x * k, y: oy + (y + BAR) * k });
	const mid = (b: { x: number; y: number; w: number; h: number }) => at(b.x + b.w / 2, b.y + b.h / 2);
	const rest: Cam = { s: 1, x: w / 2, y: h / 2 };
	const start = scene('demo').start;
	const end = scene('demo').end;
	const close = { s: tall ? 1.55 : 1.7, ...mid(BOX.ask) };
	const cam = camAt(t, [
		[start, rest],
		[DEMO.focus - 0.2, rest],
		[DEMO.focus + 0.8, close],
		[DEMO.send + 0.1, close],
		[DEMO.answer + 0.7, { s: tall ? 1.3 : 1.28, ...mid(BOX.answer) }],
		[end, { s: tall ? 1.36 : 1.34, ...mid(BOX.answer) }],
	]);
	const pointer = pathAt(t, [
		[start + 0.2, at(1180, 760)],
		[DEMO.focus - 0.1, at(BOX.ask.x + 300, BOX.ask.y + 50)],
		[ask.start + 1, at(BOX.ask.x + 300, BOX.ask.y + 50)],
		[DEMO.send - 0.1, mid(BOX.send)],
		[DEMO.send + 0.4, mid(BOX.send)],
		[DEMO.answer + 0.6, at(1260, 560)],
	]);
	const rise = sp(t, start - 0.15);
	const out = ramp(t, end - 0.25, end);
	const label = ramp(t, DEMO.answer + 0.4, DEMO.answer + 0.8);
	return (
		<AbsoluteFill>
			<Backdrop t={t} />
			<AbsoluteFill style={{ opacity: Math.min(1, rise * 1.4) * (1 - out), transform: `translateY(${(1 - rise) * 160}px)` }}>
				<Camera cam={cam}>
					<BrowserWindow w={APP.w} h={APP.h} bar={BAR} style={{ left: ox, top: oy, transform: `scale(${k})`, transformOrigin: '0 0' }}>
						<DemoApp t={t} ask={ask} sentAt={DEMO.send} answerAt={DEMO.answer} />
					</BrowserWindow>
					<Cursor t={t} at={pointer} clicks={[DEMO.focus, DEMO.send]} size={30} />
				</Camera>
			</AbsoluteFill>
			<div style={{ position: 'absolute', right: 44 * u, bottom: 34 * u, font: `400 ${17 * u}px ${SANS}`, color: BRAND.muted, opacity: 0.8 * label * (1 - out) }}>Simulated and shortened</div>
		</AbsoluteFill>
	);
};
