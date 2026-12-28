// A virtual clock for replaying a real page inside the film (see references/page-replay.md). Remotion renders frames out of
// order and in parallel, so every frame mounts the page fresh and replays its script up to that moment. Timers, animation
// frames, CSS transitions and Web Animations all run on this clock instead of the browser's.

const FRAME = 1000 / 120; // the page's animation frames, in ms

/** Pauses every animation under `root` and puts it where it should be. */
export class AnimClock {
	private started = new Map<Animation, number>();
	constructor(private readonly root: HTMLElement) {}

	/** Notes animations that began since the last call as starting at `time`. */
	register(time: number) {
		for (const a of this.root.getAnimations({ subtree: true })) {
			if (this.started.has(a)) continue;
			a.pause();
			this.started.set(a, time);
		}
	}
	seek(time: number) {
		for (const [a, start] of this.started) {
			if (a.playState === 'idle') this.started.delete(a);
			else a.currentTime = Math.max(0, time - start);
		}
	}
	/** Changes the page at `time`: running animations stand where they should, then the change starts its own. */
	act(time: number, change: () => void) {
		this.seek(time);
		change();
		void this.root.getBoundingClientRect(); // a style update, so transitions start from the values just set
		this.register(time);
	}
	/** Writes where every animation stands into plain styles and drops the animations. The compositor can draw a paused
	 *  animation at its start or its end, above all in the first frame a tab renders. Call it last. */
	bake() {
		const values: [HTMLElement | SVGElement, string, string][] = [];
		const done: Animation[] = [];
		for (const a of this.started.keys()) {
			const e = a.effect as KeyframeEffect | null;
			const target = e?.target;
			// styles can't be written to a pseudo-element: those animations stay paused where they are
			if (!e || e.pseudoElement || !(target instanceof HTMLElement || target instanceof SVGElement)) continue;
			const style = getComputedStyle(target);
			const names = new Set(e.getKeyframes().flatMap((k) => Object.keys(k)));
			for (const name of names) {
				if (['offset', 'computedOffset', 'easing', 'composite'].includes(name)) continue;
				const css = name.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`);
				values.push([target, css, style.getPropertyValue(css)]);
			}
			done.push(a);
		}
		// everything is read before anything is written; without `transition: none` a written value starts a new transition
		for (const [target] of values) target.style.setProperty('transition', 'none', 'important');
		for (const [target, css, value] of values) target.style.setProperty(css, value, 'important');
		for (const a of done) {
			a.cancel();
			this.started.delete(a);
		}
	}
}

export class VirtualClock {
	now = 0; // ms
	private frame = 0;
	private id = 1;
	private rafs = new Map<number, (time: number) => void>();
	private timers: { id: number; at: number; fn: () => void }[] = [];
	constructor(private readonly anims: AnimClock) {}

	requestAnimationFrame = (cb: (time: number) => void) => (this.rafs.set(this.id, cb), this.id++);
	cancelAnimationFrame = (id: number) => void this.rafs.delete(id);
	setTimeout = (fn: () => void, ms = 0) => (this.timers.push({ id: this.id, at: this.now + ms, fn }), this.id++);
	clearTimeout = (id?: number) => void (this.timers = this.timers.filter((t) => t.id !== id));

	/** Runs every timer and animation frame up to `time`. Without `inclusive`, whatever lands exactly on `time` waits, so
	 *  input at that moment comes first, as it does in a browser. */
	advance(time: number, inclusive = true) {
		for (;;) {
			const frame = (this.frame + 1) * FRAME;
			const timer = Math.min(Infinity, ...this.timers.map((t) => t.at));
			const next = Math.min(frame, timer);
			if (next > time + (inclusive ? 1e-6 : -1e-6)) break;
			this.now = next;
			if (timer <= frame) {
				const due = this.timers.filter((t) => t.at <= next + 1e-6);
				this.timers = this.timers.filter((t) => t.at > next + 1e-6);
				due.forEach((t) => this.anims.act(next, t.fn));
			} else {
				this.frame += 1;
				const batch = [...this.rafs.values()];
				this.rafs.clear();
				batch.forEach((cb) => cb(next));
				this.anims.register(next);
			}
		}
		this.now = Math.max(this.now, time);
	}
}

export type PageEvent = { t: number; run: () => void };
/** Replays `events` (page ms, sorted) up to `time`. Call it in useLayoutEffect on a page mounted fresh for this frame. */
export const replay = (root: HTMLElement, time: number, events: (clock: VirtualClock) => PageEvent[]) => {
	const anims = new AnimClock(root);
	const clock = new VirtualClock(anims);
	anims.register(0);
	for (const e of events(clock)) {
		if (e.t > time + 1e-6) break;
		clock.advance(e.t, false);
		anims.act(e.t, e.run);
	}
	clock.advance(time);
	anims.seek(time);
	anims.bake();
};

/** Seeded randomness, so every frame draws the same picture. Never use Math.random() in a film. */
export const seeded = (seed: number) => {
	let s = seed % 2147483647 || 1;
	return () => (s = (s * 16807) % 2147483647) / 2147483647;
};
