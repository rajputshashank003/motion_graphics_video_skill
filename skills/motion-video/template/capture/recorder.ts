// Records real UI motion as sharp, evenly timed frames.
//
// Screen recorders drop frames and only give CSS-size pixels. Here the page runs SLOW times slower (CSS animations through
// CDP, JavaScript time through slow_clock) while screenshots are taken in a loop at DPR times the size. frames_to_video.py
// speeds the result back up, so a 70 ms screenshot still gives about 170 pictures for each second of film.
// The pointer, every key and every clicked box are logged in film seconds: the film draws its own cursor from that log and
// plays exactly one sound per real keystroke.
import type { Browser, BrowserContextOptions, CDPSession, Locator, Page } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

export const SLOW = Number(process.env.SLOW ?? 12);
export const DPR = Number(process.env.DPR ?? 3);
const OUT = path.resolve('out', 'motion');

/** Runs in the page: slows timers, dates, performance.now and animation-frame times, so JS-driven UI keeps its real speed. */
const slow_clock = (slow: number) => {
	const real_perf = performance.now.bind(performance);
	const real_now = Date.now;
	const p0 = real_perf();
	const d0 = real_now();
	const now = () => d0 + (real_now() - d0) / slow;
	performance.now = () => p0 + (real_perf() - p0) / slow;
	const RealDate = Date;
	window.Date = class extends RealDate {
		constructor(...args: unknown[]) {
			if (args.length) super(...(args as [number]));
			else super(now());
		}
		static now() {
			return now();
		}
	} as DateConstructor;
	const timeout = window.setTimeout.bind(window);
	const interval = window.setInterval.bind(window);
	window.setTimeout = ((fn: TimerHandler, ms = 0, ...rest: unknown[]) => timeout(fn, (Number(ms) || 0) * slow, ...rest)) as typeof window.setTimeout;
	window.setInterval = ((fn: TimerHandler, ms = 0, ...rest: unknown[]) => interval(fn, (Number(ms) || 0) * slow, ...rest)) as typeof window.setInterval;
	const raf = window.requestAnimationFrame.bind(window);
	window.requestAnimationFrame = (cb) => raf((t) => cb(p0 + (t - p0) / slow));
};
/** Runs in the page: no red spelling underlines in the film. */
const no_spellcheck = () => {
	const off = () => document.querySelectorAll('input, textarea, [contenteditable]').forEach((el) => el.setAttribute('spellcheck', 'false'));
	document.addEventListener('DOMContentLoaded', () => {
		off();
		new MutationObserver(off).observe(document.body, { childList: true, subtree: true });
	});
};

/** A page set up for filming. `options` takes theme, login state, http credentials and so on. */
export async function film_page(browser: Browser, url: string, size: { width: number; height: number }, options: BrowserContextOptions = {}): Promise<Page> {
	const context = await browser.newContext({
		viewport: size,
		deviceScaleFactor: DPR,
		colorScheme: 'dark',
		timezoneId: 'UTC', // pinned: a greeting or date that changes between two takes breaks the cut
		locale: 'en-US',
		...options,
	});
	await context.addInitScript(no_spellcheck);
	await context.addInitScript(slow_clock, SLOW);
	const page = await context.newPage();
	await page.goto(url);
	await page.waitForLoadState('networkidle').catch(() => undefined);
	await page.waitForTimeout(500 + 200 * SLOW); // entrance animations run slowed too
	return page;
}

type Box = { x: number; y: number; w: number; h: number };

export class Recorder {
	private frames: number[] = [];
	private pointer: { t: number; x: number; y: number; down: boolean }[] = [];
	private keys: { t: number; key: string }[] = [];
	private clicks: (Box & { t: number; label: string })[] = [];
	private marks: Record<string, Box> = {};
	private x = 0;
	private y = 0;
	private down = false;
	private stopped = false;
	private paused = false;
	private drift = 0; // time that drag steps overran, taken out of every later timestamp
	private busy: Promise<void> = Promise.resolve();
	private loop: Promise<void> = Promise.resolve();
	private cdp!: CDPSession;
	private dir: string;

	constructor(
		readonly page: Page,
		readonly name: string,
	) {
		this.dir = path.join(OUT, name);
		fs.rmSync(this.dir, { recursive: true, force: true });
		fs.mkdirSync(this.dir, { recursive: true });
	}

	private now = () => Date.now() / 1000 - this.drift;
	private log = () => this.pointer.push({ t: this.now(), x: this.x, y: this.y, down: this.down });
	private pause = (ms: number) => new Promise<void>((done) => setTimeout(done, ms * SLOW));

	async start(x = 0, y = 0) {
		this.x = x;
		this.y = y;
		await this.page.mouse.move(x, y);
		this.cdp = await this.page.context().newCDPSession(this.page);
		await this.cdp.send('Animation.enable');
		await this.cdp.send('Animation.setPlaybackRate', { playbackRate: 1 / SLOW });
		this.log();
		this.loop = (async () => {
			while (!this.stopped) {
				if (this.paused) {
					await new Promise((done) => setTimeout(done, 2));
					continue;
				}
				this.busy = this.shot(this.stamp());
				await this.busy;
			}
		})();
	}

	private stamp = () => Math.max(this.now(), (this.frames.at(-1) ?? 0) + 0.0001);

	private async shot(stamp: number) {
		const { width, height } = this.page.viewportSize()!;
		const r = await this.cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 90, optimizeForSpeed: true, clip: { x: 0, y: 0, width, height, scale: DPR } }); // without the scale the pictures are only CSS-size
		fs.writeFileSync(path.join(this.dir, `${String(this.frames.length).padStart(5, '0')}.jpg`), Buffer.from(r.data, 'base64'));
		this.frames.push(stamp);
	}

	/** An eased move that takes `ms` of film time. With the button down it is a drag, filmed one step at a time. */
	async move(x: number, y: number, ms = 600) {
		const [sx, sy] = [this.x, this.y];
		const steps = Math.max(1, Math.round(ms / 8));
		for (let i = 1; i <= steps; i++) {
			const t = i / steps;
			const e = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
			this.x = sx + (x - sx) * e;
			this.y = sy + (y - sy) * e;
			if (this.down) {
				await this.drag_step();
				continue;
			}
			await this.page.mouse.move(this.x, this.y);
			this.log();
			await this.pause(8);
		}
	}

	/** Pointer moves, the page paints, one picture, stamped with the step's ideal time. Filmed freely, about a third of drag
	 *  steps are captured before the page has repainted, and the drag stutters. */
	private async drag_step() {
		const nominal = (8 * SLOW) / 1000;
		const began = Date.now() / 1000;
		const stamp = this.stamp();
		this.paused = true;
		await this.busy;
		await this.page.mouse.move(this.x, this.y);
		await this.page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
		this.pointer.push({ t: stamp, x: this.x, y: this.y, down: true });
		await this.shot(stamp);
		const spent = Date.now() / 1000 - began;
		if (spent > nominal) this.drift += spent - nominal;
		else await new Promise((done) => setTimeout(done, (nominal - spent) * 1000));
		this.paused = false;
	}

	async press() {
		this.down = true;
		await this.page.mouse.down();
		this.log();
	}
	async release() {
		this.down = false;
		await this.page.mouse.up();
		this.log();
	}

	private async box(target: Locator): Promise<Box> {
		const b = await target.boundingBox();
		if (!b) throw new Error(`${this.name}: that element is not on screen`);
		return { x: b.x, y: b.y, w: b.width, h: b.height };
	}
	/** Moves to an element and clicks it. Its box is logged, so an effect can be drawn over exactly that button. */
	async click(target: Locator, ms = 600, dx = 0.5, dy = 0.5) {
		const b = await this.box(target);
		await this.move(b.x + b.w * dx, b.y + b.h * dy, ms);
		await this.pause(70);
		const label = (await target.getAttribute('aria-label')) ?? (await target.innerText().catch(() => ''));
		this.clicks.push({ t: this.now(), ...b, label: label.slice(0, 60) });
		await this.press();
		await this.pause(80);
		await this.release();
	}
	/** Types one key every `ms` of film time: make it a fraction of a beat (125 is a 16th note at 120 bpm). */
	async type(text: string, ms = 125) {
		for (const key of text) {
			await this.page.keyboard.type(key);
			this.keys.push({ t: this.now(), key });
			await this.pause(ms);
		}
	}
	async key(key: string) {
		await this.page.keyboard.press(key);
		this.keys.push({ t: this.now(), key });
	}
	/** Logs an element's box under a name. Draw glows and labels from this, never from coordinates typed by hand. */
	async mark(name: string, target: Locator) {
		this.marks[name] = await this.box(target);
	}
	async wait(ms: number) {
		await this.pause(ms);
		this.log();
	}

	/** Clips recorded together (say, laptop and phone) share one t0: pass Math.min of their `first`. */
	get first() {
		return this.frames[0];
	}
	async stop(t0?: number) {
		this.stopped = true;
		await this.loop;
		const zero = t0 ?? this.frames[0];
		const s = (t: number) => +((t - zero) / SLOW).toFixed(4);
		const at = <E extends { t: number }>(list: E[]) => list.map((e) => ({ ...e, t: s(e.t) }));
		fs.writeFileSync(path.join(this.dir, 'timeline.json'), JSON.stringify({ frames: this.frames.map(s), pointer: at(this.pointer), keys: at(this.keys), clicks: at(this.clicks), marks: this.marks }));
	}
}
