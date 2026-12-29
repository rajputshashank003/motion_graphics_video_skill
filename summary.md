# Summary

What this repository is, what each file is for, and what changed. Update it in the same pull request as your change.

**In one line:** skills that let any coding agent make motion-graphics videos in code, from the first question to a checked 4K 60 fps film.

**How a film is made:** questions -> plan with a "Done means" list -> crew review loop -> user checks the script and says yes -> 4K trailer -> user's yes -> film -> checks and crew loop until every line is met -> delivery -> offer to send lessons back.

**The one idea behind the code:** `film.json` holds tempo, scenes, cuts, music and voice lines. TypeScript and Python both read it, so picture and sound can't drift apart.

## Skills

| Skill | Use it to |
|---|---|
| [motion-video](skills/motion-video/SKILL.md) | Make or change a video |
| [video-review](skills/video-review/SKILL.md) | Look at a video as contact sheets (`frames.sh`), find a glitch, study an example |
| [loop-engineering](skills/loop-engineering/SKILL.md) | Keep improving any work until it is what the user wanted |

## motion-video: guides (`skills/motion-video/references/`)

| File | About |
|---|---|
| `intake.md` | The questions to ask, their defaults, and "example" versus "use exactly" |
| `story.md` | Idea, script, pacing, and the `PLAN.md` template |
| `review-loop.md` | "Done means", the crew of 15 seats, scores, the loop, part or whole render, the log |
| `animation.md` | Motion rules, signature moves, type, smoothness |
| `real-ui.md` | Filming the real app with the recorder |
| `page-replay.md` | Replaying a real page frame by frame on a virtual clock |
| `sound.md` | Music in short, effects, voice, the mix |
| `music.md` | Studying a track in numbers, composing, instruments, checking |
| `quality.md` | Every check on a render, and how to read the numbers |
| `troubleshooting.md` | What you see, why, and the fix |
| `rights.md` | Copyright, licences, privacy, sensitive subjects |
| `contribute.md` | Offering a pull request to this repository, with the user's yes |

## motion-video: styles (`skills/motion-video/styles/`)

`README.md` helps to choose. Recipes: `product-launch.md`, `narrated-ad.md`, `brand-film.md`, `vertical-reel.md`, `detail-film.md`, `kinetic-type.md`, `place-ad.md`, `feature-demo.md`.

## motion-video: the starter (`skills/motion-video/template/`)

| File | Does |
|---|---|
| `film.json` | The clock: brand, shape (wide or tall), tempo, scenes, trailer, music, voice lines |
| `package.json`, `package-lock.json`, `tsconfig.json`, `remotion.config.ts`, `.env.example`, `.gitignore` | Setup. `npm run doctor`, `audio`, `dev`, `trailer`, `render`, `types` |
| `src/timeline.ts` | Beats and spoken words to film seconds; typing and its key sounds |
| `src/voice.json` | Word times and spoken stretches, written by `voice.py` |
| `src/kit.tsx` | Springs, camera, cursor, type, devices, backdrops |
| `src/index.ts`, `src/Root.tsx`, `src/Film.tsx`, `src/Trailer.tsx` | Entry, the four compositions, the film, the trailer cut from it |
| `src/Sound.tsx` | Every sound cue, at times exported by the scenes; music dips under speech |
| `src/live.tsx` | Plays recordings of the real app with their pointer and key logs |
| `src/replay-clock.ts` | Virtual clock for page replay |
| `src/scenes/` | Five example scenes and a stand-in app. Replace them |
| `capture/recorder.ts`, `capture/example.spec.ts`, `capture/example.html`, `capture/playwright.config.ts` | Records a page at 3x, slowed 12 times |
| `capture/frames_to_video.py` | Those pictures to an even 120 fps clip and a log |
| `scripts/doctor.py` | Is this computer ready? |
| `scripts/check_config.py` | Finds mistakes in `film.json` before a render does |
| `scripts/film_config.py`, `scripts/probe.py` | `film.json` and ffmpeg helpers for the other scripts |
| `scripts/make_sfx.py`, `scripts/instruments.py`, `scripts/compose_music.py` | Effects, instruments, score in four styles |
| `scripts/analyze_track.py`, `scripts/check_music.py` | Describe any track in numbers; find what is wrong with a score |
| `scripts/voice.py` | Generate, place or take a voice; verify it in the mix |
| `scripts/render_film.sh`, `scripts/rerender_part.py`, `scripts/patch_frames.py` | Whole film, some seconds, single frames |
| `scripts/check_film.py`, `scripts/cam_track.py`, `scripts/sync_check.py` | Colours, glitches and loudness, camera smoothness, key sounds. Each exits with an error when its limit is missed |

## The repository

`AGENTS.md` is the way in for every agent; `CLAUDE.md` and `GEMINI.md` point to it. `README.md` is for people. Its "Examples" section links two published films; their pictures are `examples/clack.jpg` and `examples/costop.jpg`. `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` make it a Claude Code plugin; it has no version number on purpose, so that every change on `main` reaches the people who installed it. `.github/pull_request_template.md`, `.github/workflows/checks.yml` and `.github/check_docs.py` keep pull requests in shape. `.github/test_checks.py` runs the film checks on good clips and on clips broken on purpose. `.github/ISSUE_TEMPLATE/` (`bug.yml`, `idea.yml`, `config.yml`) shapes issues. `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` and `SECURITY.md` are for people who take part. `LICENSE` is MIT.

## Known limits

- Most agents can't hear or watch. The checks measure; a person has to listen and look.
- Generated voices were tested against a stand-in server, not with paid credits.
- Tempo detection can read double on slow music without drums, and keys are a guess.
- Runs on macOS and Linux; on Windows use WSL.

## Changes

- **True colours, and checks that can't be fooled**: films are stored with HD colours, so a brand red stays that red; the trailer dips its music at the same words as the film; the camera check follows titles and logos, and says so when it could not measure; the voice check fails when the words are wrong and ignores punctuation; more mistakes in `film.json` are named before a render; phone clips get upright contact sheets; people who installed the plugin receive updates again.
- **Stricter checks and a script check**: the user reads and changes the whole script before anything is built; camera and typing checks fail when their limit is missed; each key sound is paired with one letter; `film.json` is checked first; the trailer has the film's shape; tests with broken clips and a small render on every pull request; a buyer written for each film, a claims table, three ideas before the plan, one rule for scores.
- **Examples**: two published launch films in the README, each with its style.
- **Lessons from finished films**: a first frame that isn't empty, checks for phone size and muted viewing, answering each problem in order, holding everything but one thing still, saving the brand colour for the name.
- **Improvements**: loop-engineering skill and "Done means" list; user's stand-in in the crew; weighted scores with a floor for each area; rules for repairing a stuck loop and for not breaking what works; `doctor.py`; `own` music is never overwritten; voice lines aren't paid for twice after a broken connection; peaks over -1 dBFS corrected after encoding; trailers fade out; typing works by visible letters in every script; voices and recordings are git-ignored; checks on every pull request, including its branch name and title; contribution, security and conduct guides, issue forms; this summary.
- **Music**: four composer styles, instruments, deeper track analysis, score check, music guide.
- **First version**: intake, eight styles, trailer, review loops, starter, recorder, render checks, contribution guide.
