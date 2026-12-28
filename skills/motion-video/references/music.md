# Music: hear it in numbers, write it in code

You can't listen, so work the way a deaf composer would: measure, picture, reason, measure again. This guide covers how to study a track, how to write a new one, how to build instruments, and how to check the result. Then ask the user to listen: only a person can say whether it moves them.

```bash
python3 scripts/analyze_track.py ref/example.mp4     # what is this track like?
python3 scripts/compose_music.py calm                # write one (or set music.style in film.json)
python3 scripts/check_music.py                       # what is wrong with it?
```

## 1. Study a track

`analyze_track.py` takes any audio or video file. This is what it says, and what it means for a film:

| Line | How to read it |
|---|---|
| `bpm` | Speed. Under 80 is calm or grave, 90-110 relaxed, 115-130 driving. It may report half or double, above all for slow music without drums (a 76 bpm piano piece reads 152): the right one is where a person would tap. Then two `bars` in the lines below are one real bar |
| `first_beat_s` | Where beat one of the grid sits. Shift the track by this much, so beats fall on scene cuts |
| `key` | Major usually feels open, minor serious. It is a guess, and relatives such as C major and A or E minor are often confused; `key_if_wrong` is the runner-up |
| `energy, one mark a bar` | The shape, and the most useful line. Look for a low start, steps up, a dip before the biggest bar |
| `rhythm low / mid / high` | One bar as 16 steps. `X` strong, `x` weak. Low is kick and bass, mid the chords and melody, high the hats and claps. An `X` at the start of all four groups in the low line is four-on-the-floor; gaps make it bounce. Only trust it for music with a steady beat |
| `new_sounds_per_beat` | How busy it is. High over 2 feels urgent, under 0.5 spacious |
| `tone_percent` | Where the weight is. A lot of `bass` feels big, a lot of `body` warm or muddy, a lot of `voice range` gets in a narrator's way |
| `drops_s` | Where the bass returns after a gap. Put the most important word, cut or reveal there |
| `quiet_s` | Silences and breaths. Good places for a line of speech |

With a video, compare these times with its cuts (`video-review` skill): how many beats does a shot last, what does the picture do in the silence, does the drop land on the reveal? That relation is what makes a film feel made, and it can be learned from anyone.

## 2. Learn from it without copying it

Write a short brief from the numbers, then close the example and compose from the brief alone:

> 122 bpm, major. Starts with almost nothing, full from bar 3, one beat of silence before the name. Bouncy bass with gaps, soft wood on top, no cymbals. Busy but light. Long warm chord at the end.

| Free to take | Leave alone |
|---|---|
| Tempo, mood, major or minor | The melody, or a hook that can be recognised |
| The shape: bed, build, stop, drop, rest | The audio itself, even one second or one drum hit |
| Kinds of instrument, how busy it is | Its exact bass line, or chords and rhythm and sound together |
| Where silence falls against the picture | "Make it sound just like *that song*" |

If someone would say "isn't that the music from...", start again with another tempo, chord order and lead instrument. Never build the score out of slices of the example.

## 3. Choose a style

Set `music.style` in `film.json`:

| `style` | Feels | Set `bpm` | Made of | Good for |
|---|---|---|---|---|
| `upbeat` | Confident, bouncy | 110-128 | Plucked bass, marimba, kick, claps, shaker | Launch films, feature demos |
| `playful` | Light, a bit cheeky | 95-115 | Pizzicato, swung marimba, finger snaps | Consumer apps, reels, kinetic type |
| `calm` | Warm, unhurried | 66-88 | Soft piano, air, strings when full; no drums | Brand films, homes, wellbeing, narration |
| `dramatic` | Tense, large | 70-95 | Drone, low strings, rare deep hits, bells | Problem scenes, trailers, serious subjects |

Then shape it with the film's own scenes:

| Setting | Does |
|---|---|
| `groove_from` | Everything before this scene is only a thin bed |
| `stop_before`, `stop_beats` | Silence before these scenes. One or two in a film; more and it loses its force |
| `quiet` | Thin music under these scenes: a voice, a delicate moment |
| `full` | An extra layer: the wall of screens, the promise |
| `resolve_at` | The last long chord starts here |
| `chords` | Optional. Your own, one list a bar: `[root, note, note, note]` as MIDI numbers |

A good curve for 30 seconds: bed, normal, quiet under the explanation, full, stop, last chord.

## 4. Chords and rhythm, enough to write

MIDI numbers: 60 is middle C, +1 a semitone, +12 an octave. Major chord: root, +4, +7. Minor: root, +3, +7. Adding +10, +11 or +14 makes it softer and more modern.

| Feeling | Chords | As `chords` |
|---|---|---|
| Hopeful, forward | C, Am, F, G | `[[48,60,64,67,71],[45,57,60,64,67],[41,57,60,65,69],[43,55,59,62,67]]` |
| Warm, reflective | F, C, Am, G | `[[41,57,60,64,67],[48,55,60,64,67],[45,57,60,64,67],[43,55,59,62,69]]` |
| Cheeky | C6, Dm, G7, C | `[[48,60,64,67,69],[50,57,62,65,69],[43,59,62,65,67],[48,60,64,67,72]]` |
| Grave, rising | Dm, Bb, F, A | `[[38,57,62,65,69],[46,58,62,65,70],[41,57,60,65,69],[45,57,61,64,69]]` |
| Floating, open | Csus2, Gsus4 | `[[48,55,60,62,67],[43,55,60,62,67]]` |

- **Keep hands still.** Move each note of a chord to the nearest note of the next one. Jumping chords sound like a beginner.
- **Give each part its own floor.** Root at 36-50, chords at 55-70, melody at 72-88. Two parts in the same octave blur.
- **To change the key**, add the same number to every note.
- **Groove is in the gaps.** Kick on 1 and 3, clap or snap on 2 and 4, bass between them. Taking a note away often helps more than adding one. For swing, play off-beats at 0.6 of the beat instead of 0.5.
- **Repeat, then change.** Say a phrase twice, change its end the third time, leave a hole in the fourth.
- **A hand is not a grid.** Up to 12 ms late and 20% softer or louder makes piano and strings human. Keep kick and bass exact.

For music from a particular culture or faith, learn its scale, instruments and rhythm first, and prefer a licensed recording of real players. An imitation made of sine waves is heard as careless by the people it is meant to honour.

## 5. How the instruments are made

They are in `scripts/instruments.py`. Every sound is three decisions: which **overtones**, how it **starts**, how it **fades**.

| Sound | Overtones | Start | Fade |
|---|---|---|---|
| Marimba | The note and one near 4x | 1 ms | 0.3 s, overtone gone at once |
| Piano | Ten, slightly stretched, softer going up | 4 ms | Quick, then long; high ones first |
| Plucked string | Many, 1/k | 2 ms | High ones much faster |
| Bell | Not whole multiples: 1, 2, 2.76, 5.4 | 2 ms | Long |
| Strings | Four detuned saws a note, filtered, vibrato | 0.6 s | 0.7 s |
| Pad | Two detuned sines | 0.35 s | 0.4 s |
| Drone | Low saws under 320 Hz, slow swell | 0.8 s | 0.8 s |
| Kick, low hit | A sine falling to 40-50 Hz | At once | 0.3 s, 1.5 s |
| Clap, snap, shaker, hat | Noise in a band; higher is thinner | At once | 0.05-0.2 s |

Two things make it sound real: overtones fade at **different speeds**, and everything sits in one **room** (`in_room`: short and dry is close and playful, long is large and serious).

To add an instrument, write one function that returns an array starting on its attack, at about the peak level of its neighbours. A flute is a sine, a weak second overtone and breath noise at the note's pitch. An organ is sines at 1, 2, 3, 4 and 6 times the note with no fade.

To add a style, write one function that plays one bar: `def mine(bar, t0, root, tones, level)`, where `level` runs from 0 (bed) to 3 (full). Add it to `STYLES` with its last instrument, room, and chords. Build it in this order and check after each: chords, bass, rhythm, melody. If it doesn't work with chords and bass alone, more layers won't save it.

## 6. Check it

`check_music.py` stops on: wrong length or tempo, clipping, stops that aren't silent, mud, sound that vanishes in mono, a flat curve, more than four equal bars in a row, a chopped ending, and a voice less than 8 dB over the music. Fix the cause:

| It says | Do |
|---|---|
| Muddy | Thin the pad, or move one part up an octave. Turning it up won't help |
| The voice is only n dB over | Put the scene in `quiet`; then fewer notes between 500 and 4000 Hz; only then less volume |
| Flat | A thinner opening, a `quiet` scene, a `full` one |
| Bars are the same | Vary the phrase with `bar % 4`, or the chords |
| Cuts will miss the beat | The track isn't at the film's `bpm`: change `bpm`, not the track's speed |

Then the sound seat of the [review loop](review-loop.md) reads `analyze_track.py` on the score. Is the energy curve the film's curve? Does the loudest bar sit under the most important picture? Does the silence come before the reveal?

Last, **ask the user to listen**, in the trailer already, with a real question: "Too busy, too sweet, too serious, or right?" Offer two styles rather than one; people know what they like when they can compare.

## Using a track the user has the rights to

1. Convert it: `ffmpeg -i track.mp3 -ss <first_beat_s> -ar 48000 public/music.wav`.
2. Set `bpm` to the measured value, and lay out scenes so the reveal falls on a time in `drops_s`.
3. To shorten it, cut out whole bars from one beat one to another, with a 10 ms crossfade. Keep the real ending.
4. Prefer an instrumental: sung words fight a narrator.
5. `check_music.py` still applies, though `stop_before` won't match unless you cut the silences in. Set it to `[]` if the track has none.

Don't run `npm run audio` or `compose_music.py` afterwards: they write the same file.
