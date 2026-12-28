# Contributing

Thank you for helping. Fixes, lessons from real films, new styles, instruments and clearer wording are all welcome, by hand or through your coding agent.

## Before you start

- **Small fix?** Open a pull request.
- **Something bigger**, such as a new style, a new tool or a changed step? Open an issue first, so nobody works for nothing.
- Look through open and closed issues and pull requests for the same idea.

## Make the change

```bash
gh repo fork rajputshashank003/motion_graphics_video_skill --clone
cd motion_graphics_video_skill && git switch -c fix-short-name      # feat-, fix-, chore- or docs-
cd skills/motion-video/template && npm install
python3 -m venv .venv && source .venv/bin/activate && pip install numpy
npm run doctor
```

[summary.md](summary.md) says what every file is for, and [AGENTS.md](AGENTS.md) where a new lesson, style or check belongs.

## What makes a good change

- **The right name.** The branch starts with `feat-`, `fix-`, `chore-` or `docs-`, and the title with the same word: `fix: ...`. Other names fail the check.
- **One idea.** Two ideas are two pull requests.
- **True for other people's films**, not only yours.
- **Plain words.** Someone who has never made a video should understand it. Say what to do and why, briefly.
- **Proof.** Show the problem before and its absence after, with numbers or frames. A new check must also fail on something you broke on purpose: add both cases to `.github/test_checks.py`.
- **Nothing private and nothing borrowed**: no product, company or person names, private paths, keys, or media you can't license. Use "Your Product" and `example.com`.
- **No new dependency** without a strong reason. Python scripts use only `numpy` and the standard library.

## Check it

```bash
python3 .github/check_docs.py                        # from the repository root, after git add
python3 .github/test_checks.py                       # if you changed a check: good clips pass, broken ones fail
cd skills/motion-video/template
npm run types && npm run audio && python3 scripts/check_music.py
npm run trailer && python3 scripts/check_film.py out/trailer.mp4      # if the template changed
```

GitHub runs the quick ones on your pull request. Fill in its template: a reviewer, human or agent, should understand the change from the description alone. Update `summary.md` too.

## With a coding agent

Your agent may offer to send back something it learned while making your video. It has to ask you first and show you the diff; see [contribute.md](skills/motion-video/references/contribute.md). You are responsible for what goes out under your name, so read it.

By contributing you agree that your work is shared under the [MIT licence](LICENSE), and to the [code of conduct](CODE_OF_CONDUCT.md).
