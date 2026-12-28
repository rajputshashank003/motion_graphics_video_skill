---
name: motion-video
description: Make motion-graphics videos in code from start to finish - product launch and intro films, narrated ads, brand films, vertical reels and shorts, kinetic-type promos, silent sound-design films and app demos. Covers the intake questions, the script, a crew review loop, a 4K trailer for approval, filming or rebuilding the real product UI, voice-over (ElevenLabs or any recording), original music and sound effects, frame-exact sync, 4K 60 fps rendering and quality checks. Use when someone asks for a launch video, promo, intro, ad, reel, explainer, product demo or motion graphics, or wants an existing one changed.
---

# Motion video

You write the film as code: React scenes rendered by Remotion, sound composed in Python, everything on one clock. Nothing is dragged on a timeline by hand, so any frame can be measured, fixed and rendered again.

Do the steps in order. Two of them wait for the user: the script and plan (step 4) and the trailer (step 5). Read a reference file when its step comes up, not before.

| Step | What | Read |
|---|---|---|
| 1 | Ask the intake questions, once | [references/intake.md](references/intake.md) |
| 2 | Learn the product, choose a style | [styles/README.md](styles/README.md), then that one style |
| 3 | Write the plan: script, look, motion, sound | [references/story.md](references/story.md) |
| 4 | Crew review loop until everyone passes, then the user checks the script and approves | [references/review-loop.md](references/review-loop.md) |
| 5 | Build and show a 3-5 s trailer at 4K 60 fps; ask what to change | below |
| 6 | Build the film | [references/animation.md](references/animation.md), [references/real-ui.md](references/real-ui.md), [references/sound.md](references/sound.md), [references/music.md](references/music.md) |
| 7 | Render, check, full-crew review, fix, render the part again; repeat until it is what the user asked for | [references/quality.md](references/quality.md), [references/review-loop.md](references/review-loop.md) |
| 8 | Deliver a numbered draft | below |
| 9 | Offer to send back what you learned | [references/contribute.md](references/contribute.md) |

When something breaks, look in [references/troubleshooting.md](references/troubleshooting.md) first. Most of it has happened before.

## 1. Ask first

Send the questions in [references/intake.md](references/intake.md) in one message. Keep two kinds of files apart: **examples** to learn from, and **files to use exactly**, which the user confirms they have the rights to. All are optional and each has a default, so "just make it" is a complete answer. Answer what you can yourself before asking: if you are inside the product's repository, read it.

## 2-3. Know the product, then plan

Read the code or use the live site before writing a word. Every screen shown must exist and every claim must be provable on screen. Then copy the starter and write `PLAN.md` in it, using the template in [references/story.md](references/story.md):

```bash
cp -R <this skill>/template ./video && cd video && npm install      # ./video must not exist yet
python3 -m venv .venv && source .venv/bin/activate && pip install numpy
npm run doctor                                                      # says what is missing
```

It needs Node 20+, Python 3.10+ with `numpy`, `ffmpeg` and `bash` (on Windows, use WSL). Activate `.venv` again in every new shell. Work in its own folder; don't touch the product's code unless asked.

## 4. The review loop

Before any animation is built, the plan is reviewed by a crew: **director, writer, design engineer, sound designer, QA, first-time viewer** and **the user's stand-in**. They judge it against the "Done means" list in `PLAN.md`: every wish of the user, written so that it can be checked. Each returns PASS or a list of concrete fixes. You fix them and send the plan round again, until every seat passes the same version and every line is met. The same crew reviews the trailer, and a larger one judges the finished film (step 7). The rules, prompts and limits are in [references/review-loop.md](references/review-loop.md).

### The user has the last word on the script

The crew passing the script does not make it final. Before anything is built or any voice is made, show the user:

1. **The whole script, word for word**: every spoken line and every line on screen, scene by scene with times. Not a summary.
2. What the crew changed in it, and why, in a line or two.
3. The scene table and the "Done means" list.

Then ask: **"Is this the script you want? Tell me any line to change, cut or add."** Wait for a clear yes. If they change something, use their words, check that it still fits the time and is true, and show the changed lines again. Repeat until they say yes, then write "Script approved" with the version and date in `PLAN.md`.

From then on the words are locked. If a later review wants to change one, ask the user first.

## 5. The trailer comes before the film

Building a full film and then learning that the user wanted something else is the costliest mistake here. So:

1. Build the two or three strongest moments properly: real type, real UI, real motion, real sound.
2. List them under `trailer` in `film.json`, 3 to 5 seconds in all, cut on beats.
3. Render at full quality and check it:
   ```bash
   npm run trailer && python3 scripts/check_film.py out/trailer.mp4      # 3840x2160, 60 fps
   ```
4. Put it through one crew review, then show it and ask, in one message:
   - Is this the right look: colours, type, light or dark?
   - Pace: calmer, right, or faster?
   - Sound: music style, key and click sounds, volume?
   - Voice: is this the voice, or none?
   - Anything you never want to see in the full film?
5. Write the answers under "Preferences" in `PLAN.md`, and as new lines under "Done means". If the look changed, make a new trailer. Build the full film only after a yes.

If the user can't be asked (an unattended run), say in the delivery note that nobody approved the script or the trailer, keep both beside the film and go on with the defaults.

## 6. Build

`film.json` is the one clock: shape, tempo, scene lengths in beats, trailer cuts, music stops and voice lines. Set `shape` to `tall` for 9:16 before the trailer, so the user approves the shape they will get. `src/timeline.ts` and the Python scripts both read it.

```
film.json              brand, shape, tempo, scenes, trailer, music, voice lines
src/timeline.ts        beats and spoken words -> film seconds; typing and its key sounds
src/kit.tsx            camera, springs, type, cursor, devices, backdrops
src/scenes/*.tsx       one file per scene; each exports its moments (HOOK, DEMO...)
src/Sound.tsx          every cue uses a moment exported by a scene
src/live.tsx           plays recordings of the real app, with their pointer and key logs
src/replay-clock.ts    replays a real page frame by frame on a virtual clock
capture/               records the real app at 3x, smoothly
scripts/               sound effects, music, voice, render, part re-render, checks
```

`npm run audio` makes the sound, `python3 scripts/check_music.py` checks the score, `npm run dev` opens the preview, and `npx remotion still Film out/f.png --frame=900` gives one frame. Look at stills as you build each scene; never wait for the full render to find a layout bug.

The scenes in the template are a working example, not a house style. Replace them. Two films for two products should not look alike.

## 7. Render, check, judge, fix, repeat

```bash
bash scripts/render_film.sh                               # 1080p draft
SCALE=2 NAME=film-4k bash scripts/render_film.sh          # 4K master and a 1080p copy
python3 scripts/check_film.py out/film.mp4                # and look at the contact sheets it writes
python3 scripts/cam_track.py out/film.mp4 8 14            # is the camera smooth?
python3 scripts/sync_check.py out/film.mp4 0.4 2.0 500 480 920 120   # do the keys match the letters?
```

The times and the text box above belong to the example film: measure your own on a still. Each script exits with an error when its limit is missed, and that is a blocker until it is fixed or explained.

Never say a film is good because it rendered. Look at the sheets and run the measurements. Then the **full crew** judges the film: the seven from the plan plus editor, motion designer, art director, UI/UX designer, marketing lead, brand owner, accessibility reviewer and the skeptical buyer. Each says PASS or suggests fixes with exact times, and scores its area: every area needs 8 of 10 and the weighted total 8.5.

You read every suggestion, decide which are right, fix the cause and render again. When only the picture inside one scene changed, render just that part:

```bash
python3 scripts/rerender_part.py Film out/film.mp4 out/film-v2.mp4 11.5 13.2
```

Send the new version round again, and keep going until every seat passes the same version and every "Done means" line is met with evidence. That is what the user asked for; anything less is a draft. Then make the 4K master in full and check that file too.

## 8. Deliver

Number the drafts (`<name>-draft-1.mp4`) and never overwrite one the user has seen. Go through the "Done means" list: what is met, what isn't. Say what happens scene by scene, what you checked with the numbers, and what you could not check. Point out anything simulated, licensed or missing.

## 9. Make the skill better

If you hit a bug in this skill, or learned something the next person would need, note it in `LESSONS.md` as you go. Once the film is delivered, tell the user in one sentence what you found and **ask** whether to open a pull request on the skill's repository. Only after a clear yes, follow [references/contribute.md](references/contribute.md): it covers the title, the description for reviewers, the proof, and keeping the user's project out of it.

## Rules that always hold

- **True.** No invented features, statistics, reviews or logos. Simulated or shortened moments carry a small "Simulated" label.
- **Inspired, not copied.** From a reference film take the pace, structure and energy. Don't take its music, footage, characters, logos or exact shots. See [references/rights.md](references/rights.md).
- **Private data stays out of frame.** Film demo data, never someone's real account, email, keys or customers.
- **Keys stay in `.env`.** Ask the user to put them there. Never ask for a key in chat, never print one, never commit one.
- **Paid credits are the user's.** Say how many characters you need before generating, and never regenerate a line that exists.
- **Ask before publishing, uploading or pushing anything**, including a pull request to this skill.
