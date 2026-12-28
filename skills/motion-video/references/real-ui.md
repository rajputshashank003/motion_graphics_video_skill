# Showing the real product

A hand-drawn imitation of the user's own app is the first thing they notice. In order of preference:

1. **Record the real app** (`capture/`), then play the clip with `Live`.
2. **Import the real components** into a scene and drive them with `t`, or replay the real page ([page-replay.md](page-replay.md)).
3. **Move the camera over 3x stills** of the real app.
4. **Rebuild the screen** from its real CSS, measured, not guessed. Put a real screenshot next to a still and compare.

## Before filming

- Run a **production build**. Dev servers load modules lazily and stall in the middle of animations.
- Use a throwaway account and database with believable demo data: real-looking names, plausible dates, nothing private and no "test test".
- Pin what changes: time zone, language, theme, greeting, random content.
- If something looks wrong in the app, tell the user. Don't hide it in the film.
- Answers that need a server or a model can be scripted with `page.route()`. They must be things the product really does, and the shot carries a "Simulated" label.

## Recording

```bash
npx playwright test -c capture/playwright.config.ts -g motion     # try it as it is: it films example.html
python3 capture/frames_to_video.py                              # -> public/motion/<clip>.mp4 and .json
```

Copy `capture/example.spec.ts`, set `CAPTURE_URL`, change the steps. It uses installed Chrome; `PW_CHANNEL=chromium` after `npx playwright install chromium` uses Playwright's own.

Why not a screen recorder: those drop frames and only see CSS-size pixels. This one slows the whole page 12 times (`SLOW`), takes screenshots at 3x (`DPR`), then speeds it up again. A few seconds of film take a minute to record. Keep clips short, one idea each.

It also logs the pointer, every key, every clicked box, and any box you `mark()`, all in clip seconds. That log is what makes the scene exact:

```tsx
import clip from '../../public/motion/example.json';
const SEGS = [{ at: beat('demo', 0), len: 3, from: 0.2, rate: 1 }];
const EVENTS = liveEvents(SEGS, clip as Clip);              // key and click times in film seconds
// in the scene
<Live id='demo' src='motion/example.mp4' segs={SEGS} w={1440} h={900} />
// in Sound.tsx
...EVENTS.keys.map((k): Cue => ['key_1', k.at, 0.35]), ...EVENTS.downs.map((at): Cue => ['click', at, 0.45])
```

Rules learned the hard way:

- **Glows, labels and arrows come from `marks`.** Coordinates typed by hand are wrong as soon as the clip is recorded again.
- **Type on the beat.** `r.type(text, 125)` is a 16th note at 120 bpm.
- **Drags are filmed one step at a time**; the recorder does this whenever the button is down.
- **The page's JavaScript clock must be slowed too**, or anything on a timer (a rotating placeholder, a spinner) flashes 12 times too fast. The recorder does this as well.
- **Hide the real caret and pointer only if you draw your own.** Never show two.
- **Two devices at once** (copy on the laptop, paste on the phone): record both in one run and pass both the same `t0` to `stop()`.
- **WebGL and canvas** can come out blank in screenshots. Look for a DOM or 2D fallback in the app.

## Stills

`npx playwright test -c capture/playwright.config.ts -g stills` writes desktop and phone, dark and light, at 3x to `public/ui/`. That stays sharp up to about a 2.5x push-in. Make one contact sheet of them and show it to the user early; it is the quickest way to find a screen they don't want in the film.
