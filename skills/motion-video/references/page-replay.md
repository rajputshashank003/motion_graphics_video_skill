# Replaying a real page frame by frame

For a film about something that lives in its details (an editor, a game, a typing toy), a recording may not be enough: you want to push in 6x, slow down, or change one key. Then mount the real page inside Remotion and replay it on a virtual clock.

Remotion renders frame 900 before frame 12, in another tab. So each frame:

1. mounts the page's real markup and CSS from scratch,
2. replays a script of events (keys, clicks, theme changes) up to that moment,
3. sets every CSS transition and animation to where it would be by then.

`src/replay-clock.ts` does this:

```tsx
const root = useRef<HTMLDivElement>(null);
const time = useT() * 1000;
useLayoutEffect(() => {
	replay(root.current!, time, (clock) => [
		{ t: 500, run: () => page.type('h') },
		{ t: 900, run: () => page.openMenu(clock) },   // give the page clock.setTimeout instead of window.setTimeout
	]);
}, [time]);
return <div ref={root} key={time} dangerouslySetInnerHTML={{ __html: MARKUP }} />;   // the key mounts it fresh
```

What it needs:

- The page's logic must take its clock and random source as arguments. Copy the module and swap `window.setTimeout`, `requestAnimationFrame`, `performance.now` and `Math.random` for the virtual ones. Copy the CSS with a small script, so it can be brought up to date.
- Build the sound from the same event list. If the product makes its own sounds in code, run that code to a WAV and the film sounds exactly like the product.
- Cost grows with the length of the script. Start each scene's script fresh.
- Render with `CONCURRENCY=1` if zoomed-in 4K pages come out with missing layers: several tabs run out of graphics memory.

Compare a still with a screenshot of the live page before building on it.
