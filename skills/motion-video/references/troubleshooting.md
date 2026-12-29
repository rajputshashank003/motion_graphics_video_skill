# Troubleshooting

| What you see | Why | Fix |
|---|---|---|
| Render hangs at 0% | The bundled headless browser hangs on some machines | `CHROME_PATH="/path/to/chrome"` before the command; `remotion.config.ts` reads it. On macOS: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` |
| Render hangs with `--gl=swangle` | Software rendering stalls on heavy pages | Drop the flag |
| Single frames with holes or black boxes | Chrome dropped a layer: big blurs or too little graphics memory | Remove large blurs, `CONCURRENCY=1`, then `patch_frames.py` |
| A phone or card flickers black | `backdrop-filter` inside a moving layer | Use a solid or pre-blurred background |
| UI text is soft | A permanent 3D tilt, JPEG quality 80, or 1x material | Settle flat; quality 100 (set in the config); 3x captures; render at 4K |
| Zoom stutters while the pointer moves | Smoothing samples off the frame grid, or a clip rate that isn't a multiple of 0.5 | `smooth()`, `Live`; measure with `cam_track.py` |
| Drags stutter | Screenshots taken before the page repainted | `Recorder` films drags step by step; use `press`, `move`, `release` |
| Ghost copies of text | Frames were blended to fake motion blur | Don't blend; show the newest frame |
| Uneven judder every few frames | A concat list with rounded durations | Use `frames_to_video.py` |
| Something flashes far too fast | A page timer ran at real speed in a slowed recording | Film with `film_page()`, which slows the page's clock |
| A glow or label is off by some pixels | Hand-typed coordinates from an older recording | `mark()` the element and draw from it |
| Typing sounds drift | A loop, or two different clocks | `typing()` for both; `sync_check.py` |
| A word animates 30 s early | The phrase occurs twice | Pass `nth` to `spoken()` |
| "not in the voiceover" | The transcript spells it differently | Look at the words in `src/voice.json` |
| "mm" or a click before a word | A pause was cut mid-consonant | Cut at the quietest point |
| Peak above 0 dBFS after export | AAC overshoot, up to 3.5 dB on soft, dense music | `render_film.sh` measures and corrects it; do the same if you export by hand |
| Music muted online | Matched to a copyrighted track | Use the original score |
| Certificate errors in Python on macOS | python.org builds have no root certificates | `voice.py` falls back to the system's; or run "Install Certificates.command" |
| `module numpy not found` | Not installed, or the virtual environment isn't active | `python3 -m venv .venv && source .venv/bin/activate && pip install numpy`. A plain `pip install` is refused by Homebrew's and Debian's Python |
| A replayed page shows animations at their end in the first frame | The compositor draws paused animations by itself | `replay()` writes the values into plain styles; if you drive animations yourself, do the same |
| Letters show as boxes or in a plain font | The template loads Latin letters only | Add the script's subset or Noto font in `kit.tsx` |
| The user's music was replaced | `npm run audio` composed over it | Set `music.style` to `own` |
| Brand colours look wrong in the finished film (a red turns orange) | It was stored with old SD colours, Remotion's default | `Config.setColorSpace('bt709')` in `remotion.config.ts`; `check_film.py` fails without it |
| Colours differ between recordings | The theme follows the system | Set `colorScheme` in `film_page()` |
| An overlay draws in the middle of a scene but not at its start | State depends on earlier frames | Make it a function of `t` |
| `inputRange must be strictly monotonically increasing` | Two keyframes at one time | Use `ramp()`, which allows it, or move one |
