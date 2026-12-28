# Sound

Half of what feels premium is sound. Make it early: cut the picture to the music, not the other way round.

## Music

`scripts/compose_music.py` writes an original score on the beat grid of `film.json`, in one of four styles: `upbeat`, `playful`, `calm` or `dramatic`. Whatever the style, its shape is the film's:

- a thin bed under the hook, the groove when the product appears;
- **a full stop one beat before each reveal** (`stop_before`). This does more than any riser;
- a thin passage under a voice or a delicate moment (`quiet`), a fuller one for the promise (`full`);
- one long chord on the end card (`resolve_at`), then silence.

Run `python3 scripts/check_music.py` on every score. How to study an example, pick chords, build instruments and styles, or use a track the user has the rights to: **[music.md](music.md)**.

## Effects

`scripts/make_sfx.py` synthesises them. Each starts on its transient, so placing a file at time *t* means hearing it at *t*.

- **One sound per real key press**, never a typing loop. `typing()` and `keyTimes()` give the letters and the sounds the same times.
- Vary repeated sounds: five key variants, small changes in volume.
- Every click, landing and reveal gets one quiet sound. Fades and camera drifts get none.
- **Be careful with whooshes on cuts.** Many people find them cheap. Let the music carry the cut, and ask in the trailer.
- Rough levels: keys 0.3-0.4, clicks 0.45, hits 0.4, sparkle and pops 0.2-0.3, music 0.6, dipping to about 0.35 under speech.

## Voice

Three ways, all ending in `public/voiceover-master.wav` and `src/voice.json`:

```bash
# A. generate each line (needs ELEVENLABS_API_KEY in .env)
python3 scripts/voice.py voices ; python3 scripts/voice.py estimate
python3 scripts/voice.py generate ; python3 scripts/voice.py place
# B. one take the user recorded, or made on a voice website
python3 scripts/voice.py take ~/Downloads/take.mp3 0.5
# C. recordings line by line: save them as public/vo/<line id>.mp3, then
python3 scripts/voice.py place
```

- **Show the script first.** Generate only after a yes, and only once: `generate` never remakes a file. To redo a line, delete that one file. If the connection breaks while a line is being made, look at the ElevenLabs history before trying again: it may be paid for already. `public/vo/` is git-ignored, so keep a copy.
- Start with stability 0.55 and similarity 0.8. Keep voice, model and settings the same across a series: another model makes the same voice sound like another person.
- Audio tags such as `[slowly]` only work on models that support them; others read them aloud. Test one line. Emotion tags usually sound acted, so prefer punctuation and pauses.
- Some library voices can't be used through the API on free plans. The user can generate on the website and send the file.
- Leave space: the voice should finish 0.3 s before the next big sound.
- When adding a pause inside a take, cut at the **quietest** point between the words, not the midpoint, or the first consonant is clipped.
- With a key, words get exact times and `Words times={...}` can show them as they are spoken. Without one, times are estimated: fine for ducking, not for word-by-word text.
- `spoken('phrase', fallback, nth)`: a word said twice matches its first use. Pass `nth`.

## The mix

`render_film.sh` brings the film to -14 LUFS with a limiter at -3 dBFS, because AAC overshoots. It measures the finished file and turns it down again if a peak still passes -1 dBFS. `check_film.py` measures the result. Then listen, or ask the user to: you can measure sync and loudness, but not whether it is annoying.
