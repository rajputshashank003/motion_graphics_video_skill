// The animation kit. Every helper takes absolute film seconds (`useT()`), never scene-local frames, so any motion can be
// placed on a beat, a spoken word or a recorded click, and the film renders the same at any fps.
import type React from 'react';
import { createContext, useContext } from 'react';
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont as loadMono } from '@remotion/google-fonts/JetBrainsMono';
import { loadFont as loadSans } from '@remotion/google-fonts/Inter';
import { loadFont as loadSerif } from '@remotion/google-fonts/Newsreader';
import { BRAND, FPS, letters, typedCount, type Typing } from './timeline';

// Latin letters only. For another script add its subset, or its Noto font, or the film falls back to a system font.
export const SANS = loadSans('normal', { weights: ['400', '500', '600'], subsets: ['latin'] }).fontFamily;
export const SERIF = loadSerif('normal', { weights: ['400', '500'], subsets: ['latin'] }).fontFamily;
loadSerif('italic', { weights: ['400'], subsets: ['latin'] });
export const MONO = loadMono('normal', { weights: ['400', '500'], subsets: ['latin'] }).fontFamily;

/* ---------- time and easing ---------- */
export const SceneStart = createContext(0);
/** Absolute film time in seconds. */
export const useT = () => useContext(SceneStart) + useCurrentFrame() / useVideoConfig().fps;

export const SMOOTH = Easing.bezier(0.45, 0, 0.2, 1);
export const OUT = Easing.bezier(0.16, 1, 0.3, 1);
export const SNAP = Easing.bezier(0.7, 0, 0.1, 1);
/** 0 → 1 between two film times. `Infinity` means "never", and an empty range is a step. */
export const ramp = (t: number, a: number, b: number, easing: (x: number) => number = SMOOTH) =>
	!(b > a) || !Number.isFinite(b) ? Number(t >= a) : interpolate(t, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing });
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
/** Zoom in log space, so a push-in moves at an even speed. */
export const zoom = (a: number, b: number, k: number) => Math.exp(lerp(Math.log(a), Math.log(b), k));

type SpringConfig = { damping?: number; stiffness?: number; mass?: number };
export const SOFT: SpringConfig = { damping: 18, stiffness: 120, mass: 0.8 };
export const BOUNCE: SpringConfig = { damping: 11, stiffness: 170, mass: 0.65 };
export const FLAT: SpringConfig = { damping: 200, stiffness: 110 };
/** A spring that starts at film time t0. */
export const sp = (t: number, t0: number, config: SpringConfig = SOFT) => (t <= t0 ? 0 : spring({ frame: (t - t0) * FPS, fps: FPS, config }));

/* ---------- layout ---------- */
/** `u` is 1 px on a 1080 px short side: size type and spacing with it and one scene fits 16:9 and 9:16. */
export const useLayout = () => {
	const { width: w, height: h } = useVideoConfig();
	return { w, h, u: Math.min(w, h) / 1080, tall: h > w };
};

/* ---------- camera ---------- */
export type Point = { x: number; y: number };
export type Cam = Point & { s: number };
/** Keyframed camera: [film second, camera] pairs. */
export function camAt(t: number, keys: [number, Cam][], easing = SMOOTH): Cam {
	if (t <= keys[0][0]) return keys[0][1];
	for (let i = 1; i < keys.length; i++) {
		const [t0, a] = keys[i - 1];
		const [t1, b] = keys[i];
		if (t > t1) continue;
		const k = ramp(t, t0, t1, easing);
		return { s: zoom(a.s, b.s, k), x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k) };
	}
	return keys[keys.length - 1][1];
}
/** Looks at (cam.x, cam.y) with zoom cam.s. */
export const Camera: React.FC<{ cam: Cam; children: React.ReactNode }> = ({ cam, children }) => {
	const { w, h } = useLayout();
	return <AbsoluteFill style={{ transformOrigin: '0 0', transform: `translate(${w / 2 - cam.x * cam.s}px, ${h / 2 - cam.y * cam.s}px) scale(${cam.s})` }}>{children}</AbsoluteFill>;
};
/**
 * Gaussian smoothing for a camera that follows a recorded pointer. Samples sit exactly on the frame grid: with any other
 * spacing a stepped input enters the average unevenly (1,1,1,2 samples per frame) and the camera visibly judders.
 */
export function smooth(t: number, value: (t: number) => number, sigma = 0.3) {
	const n = Math.ceil(3 * sigma * FPS);
	let sum = 0;
	let weight = 0;
	for (let i = -n; i <= n; i++) {
		const o = i / FPS;
		const w = Math.exp(-(o * o) / (2 * sigma * sigma));
		sum += w * value(t + o);
		weight += w;
	}
	return sum / weight;
}

/* ---------- pointer ---------- */
export function pathAt(t: number, keys: [number, Point][]): Point {
	const { x, y } = camAt(t, keys.map(([k, p]) => [k, { ...p, s: 1 }]));
	return { x, y };
}
export const Cursor: React.FC<{ t: number; at: Point; clicks?: number[]; name?: string; size?: number }> = ({ t, at, clicks = [], name, size = 34 }) => {
	const down = clicks.some((c) => t >= c && t < c + 0.12);
	return (
		<div style={{ position: 'absolute', left: at.x, top: at.y }}>
			{clicks.map((c) => {
				const k = ramp(t, c, c + 0.5, OUT);
				return t >= c && k < 1 ? <div key={c} style={{ position: 'absolute', left: -size * k, top: -size * k, width: 2 * size * k, height: 2 * size * k, borderRadius: '50%', border: `2px solid ${BRAND.accent}`, opacity: 0.8 * (1 - k) }} /> : null;
			})}
			<div style={{ transform: `scale(${down ? 0.86 : 1})`, transformOrigin: '0 0' }}>
				<svg width={size} height={size} viewBox='0 0 24 24' style={{ display: 'block', filter: 'drop-shadow(0 3px 6px rgba(0,0,0,.45))' }}>
					<path d='M4 2.5 19.5 12l-6.8 1.6L9.3 20z' fill={BRAND.accentDeep} stroke='#fff' strokeWidth='1.6' strokeLinejoin='round' />
				</svg>
				{name ? <div style={{ position: 'absolute', left: size * 0.7, top: size * 0.85, padding: `${size * 0.15}px ${size * 0.4}px`, borderRadius: 99, background: BRAND.accentDeep, color: '#fff', font: `600 ${size * 0.5}px ${SANS}`, whiteSpace: 'nowrap' }}>{name}</div> : null}
			</div>
		</div>
	);
};

/* ---------- type ---------- */
/** Words rise out of a blur, staggered from t0 or each at its own time (`times`, e.g. when it is spoken). */
export const Words: React.FC<{ t: number; text: string; t0: number; times?: number[]; leave?: number; stagger?: number; accent?: string[]; style?: React.CSSProperties }> = ({ t, text, t0, times, leave, stagger = 0.08, accent = [], style }) => {
	const out = leave === undefined ? 0 : ramp(t, leave, leave + 0.3);
	if (out >= 1) return null;
	return (
		<div style={{ fontFamily: SERIF, lineHeight: 1.08, letterSpacing: '-0.02em', color: BRAND.ink, opacity: 1 - out, filter: out ? `blur(${out * 10}px)` : undefined, transform: `translateY(${-0.3 * out}em)`, ...style }}>
			{text.split(' ').map((word, i) => {
				const start = times?.[i] ?? t0 + Math.pow(i, 0.85) * stagger;
				const k = ramp(t, start, start + 0.45, OUT);
				const hot = accent.includes(word);
				return (
					<span key={i} style={{ display: 'inline-block', margin: '0 0.12em', opacity: k, transform: `translateY(${(1 - k) * 0.35}em)`, filter: k < 1 ? `blur(${(1 - k) * 10}px)` : undefined, fontStyle: hot ? 'italic' : undefined, color: hot ? BRAND.accent : undefined }}>
						{word}
					</span>
				);
			})}
		</div>
	);
};
/** Typed text with a caret. Its key sounds come from keyTimes() of the same Typing. */
export const Typed: React.FC<{ t: number; typing: Typing; caret?: string; until?: number }> = ({ t, typing, caret = BRAND.accent, until = Infinity }) => {
	const all = letters(typing.text);
	const n = typedCount(t, typing);
	const busy = n > 0 && n < all.length;
	return (
		<>
			{all.slice(0, n).join('')}
			{t < until ? <span style={{ display: 'inline-block', width: '0.08em', height: '1em', marginLeft: '0.06em', verticalAlign: '-0.12em', background: caret, opacity: busy || Math.floor(t * 2) % 2 === 0 ? 1 : 0 }} /> : null}
		</>
	);
};
export const Pop: React.FC<{ t: number; t0: number; from?: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ t, t0, from = 0.9, style, children }) => {
	const k = sp(t, t0);
	return <div style={{ ...style, opacity: Math.min(1, k * 1.6), transform: `translateY(${lerp(28, 0, k)}px) scale(${lerp(from, 1, k)})` }}>{children}</div>;
};
/** A count that eases to its value. Only show numbers the product can prove. */
export const Counter: React.FC<{ t: number; t0: number; t1: number; from?: number; to: number; format?: (n: number) => string }> = ({ t, t0, t1, from = 0, to, format = (n) => Math.round(n).toLocaleString('en-US') }) => (
	<span style={{ fontVariantNumeric: 'tabular-nums' }}>{format(lerp(from, to, ramp(t, t0, t1, OUT)))}</span>
);

/* ---------- backdrops ---------- */
export const Backdrop: React.FC<{ t: number }> = ({ t }) => {
	const d = Math.sin(t * 0.6) * 4;
	return (
		<AbsoluteFill style={{ background: BRAND.bg }}>
			<AbsoluteFill style={{ opacity: 0.16, background: `radial-gradient(60% 65% at ${72 + d}% -8%, ${BRAND.accent}, transparent 70%)` }} />
			<AbsoluteFill style={{ opacity: 0.08, background: `radial-gradient(50% 60% at ${8 - d}% 108%, ${BRAND.accent}, transparent 70%)` }} />
		</AbsoluteFill>
	);
};
export const Vignette: React.FC = () => <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,.45) 100%)' }} />;
/** A short flash for a hard cut on a drop. Keep `strength` under 0.6 and flashes well under three a second. */
export const Flash: React.FC<{ t: number; at: number; strength?: number }> = ({ t, at, strength = 0.4 }) => (t >= at && t < at + 0.16 ? <AbsoluteFill style={{ background: '#fff', opacity: strength * (1 - (t - at) / 0.16) }} /> : null);
/** Reveals children in a circle growing from a point: a light/dark flip that starts at its toggle. */
export const CircleReveal: React.FC<{ k: number; at: Point; children: React.ReactNode }> = ({ k, at, children }) => {
	const { w, h } = useLayout();
	return <AbsoluteFill style={{ clipPath: `circle(${k * Math.hypot(w, h)}px at ${at.x}px ${at.y}px)` }}>{children}</AbsoluteFill>;
};

/* ---------- devices ---------- */
export const BrowserWindow: React.FC<{ w: number; h: number; bar?: number; url?: string; style?: React.CSSProperties; children: React.ReactNode }> = ({ w, h, bar = 40, url = BRAND.url, style, children }) => (
	<div style={{ position: 'absolute', width: w, height: h + bar, borderRadius: 18, overflow: 'hidden', background: '#111115', boxShadow: '0 50px 140px rgba(0,0,0,.6), 0 0 0 1px rgba(255,255,255,.09)', ...style }}>
		<div style={{ height: bar, display: 'flex', alignItems: 'center', gap: 8, padding: '0 16px', background: '#18181c' }}>
			{['#ff5f57', '#febc2e', '#28c840'].map((c) => (
				<span key={c} style={{ width: 12, height: 12, borderRadius: 6, background: c }} />
			))}
			<div style={{ flex: 1, textAlign: 'center', marginRight: 52, font: `500 13px ${SANS}`, color: BRAND.muted }}>{url}</div>
		</div>
		<div style={{ position: 'relative', width: w, height: h, overflow: 'hidden' }}>{children}</div>
	</div>
);
export const Phone: React.FC<{ w?: number; h?: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ w = 390, h = 844, style, children }) => (
	<div style={{ position: 'absolute', padding: 12, borderRadius: 62, background: '#050506', boxShadow: '0 60px 140px rgba(0,0,0,.65), 0 0 0 1.5px rgba(255,255,255,.14)', ...style }}>
		<div style={{ position: 'relative', width: w, height: h, borderRadius: 50, overflow: 'hidden', background: '#000' }}>{children}</div>
	</div>
);
