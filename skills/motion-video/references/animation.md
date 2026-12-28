# Animation

## One clock

Everything is in absolute film seconds. `useT()` gives the time, `beat('demo', 3)` a beat, `spoken('get the answer', fallback)` a word. Each scene exports its moments:

```tsx
export const DEMO = { focus: beat('demo', 2), send: beat('demo', 7) };
```

`Sound.tsx` plays on `DEMO.send`, not on a copied number. Move the beat and the picture, the click and the camera move together.

## What makes it feel expensive

- **Real UI, close up.** Push in on the exact thing being used until it fills the frame, then pull back for the result. Zoom in log space (`zoom()`), or a push-in seems to slow down.
- **One thing at a time.** Dim or blur the rest. If two things move, the eye picks the wrong one.
- **Overlap.** The next move starts before the last one ends. Waiting for each to finish looks like slides.
- **Long movement, short fades.** Position 0.5-0.9 s with a strong ease-out; opacity 0.15-0.3 s.
- **Uneven stagger.** `Math.pow(i, 0.85) * step`: a run of items speeds up slightly, as a hand would.
- **Vary on purpose.** If every headline rises from below and every card slides in from the right, the film looks generated. Give each kind of thing its own way in, keep it, and let one or two moments break the pattern.
- **Everything has a reason to move.** A menu grows from its button, a theme flip starts at the toggle (`CircleReveal`), a card flies to where it is used next.
- **Stillness.** Hold the important frame. After a loud passage, one quiet second is the strongest effect there is.
- **Match cuts.** Carry a shape, colour or position across the cut.
- **Change one thing, hold the rest.** To show themes, colours or modes, keep the same words, crop and layout and swap only the option, on the beat. If the layout moves too, nobody sees what changed.
- **Save the full brand colour.** Keep it to small accents during the problem, then let it fill the frame when the name arrives. Used everywhere from the start, it has nothing left to announce.

Springs: `SOFT` for windows and cards, `BOUNCE` for small playful things only, `FLAT` for camera-like moves.

## Signature moves, and when to use them

| Move | Good for | In the template |
|---|---|---|
| Typed line with key sounds | Hooks, prompts, terminals | `typing()`, `Typed` |
| Orbiting screens around the name | Showing breadth in a launch | `scenes/Reveal.tsx` |
| Push-in on a click, then the result | Any product moment | `scenes/Demo.tsx` |
| Wall of screens zooming out, one word swapping | The promise near the end | `scenes/Wall.tsx` |
| Words appearing as they are spoken | Narrated films | `Words` with `times` |
| Counter | A true number | `Counter` |
| Circle reveal | Light to dark | `CircleReveal` |
| Hard cut with a short flash | A musical drop | `Flash` |
| Fast-forward | Skipping a wait honestly | Speed time up smoothly, then ease back to 1x |

Use two or three of them in a film, not all.

## Type

The template loads Latin letters only: for another script add that subset, or its Noto font, in `kit.tsx`, and look at a still. One display face for the story, the product's own font for UI, a mono face for commands and URLs. Sentence case. At least 40 px at 1080p for anything that must be read, 60 px on vertical. Emphasise one word a line.

## Smoothness

Judder has caused more rejected drafts than anything else, and it doesn't show up in stills.

1. **Sample on the frame grid.** When you average a moving value (a camera following a pointer), space the samples by exactly one frame, as `smooth()` does. Any other spacing makes the camera advance in 1,1,1,2 steps.
2. **Play clips at rates that advance whole clip frames.** With 120 fps clips in a 60 fps film that means 0.5, 1, 1.5, 2 and so on. `Live` refuses other rates.
3. **Smooth the zoom as well as the pan.** A stepped zoom inside a smooth pan still jumps.
4. **Don't round positions to whole pixels** in anything slow.
5. **Measure.** `cam_track.py` on every moving stretch. Counting repeated frames does not find judder.

## Rendering is not a browser session

- Frames render out of order, in several tabs. Everything must be a function of `t`: no `useState` timers, no CSS transitions, no `Math.random()` or `Date.now()`. Use `seeded()`.
- Large live blurs (`backdrop-filter`, blurs over 20 px on big layers) can drop out for single frames at 4K. Use solid colours or a pre-blurred image.
- An element left in a slight 3D tilt is drawn at low resolution. Tilt while moving, then settle flat.
- Load every font before the first frame, or the first frames use a fallback.
- Set exits to finish before the cut. Start entrances slightly before it, so no scene opens on an empty frame.

## Two shapes

`useLayout()` gives `u` (1 px at 1080) and `tall`. Size with `u`, then lay the scene out again for `tall`. Don't crop 16:9 into 9:16.
