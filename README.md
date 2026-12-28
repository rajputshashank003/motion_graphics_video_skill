# Motion graphics video skill

Give this to your coding agent and ask for a video. It asks a few questions, writes a plan, has that plan reviewed until it holds up, shows you a 3-5 second trailer in 4K, and then makes the whole film: picture, music, sound effects and voice.

Everything is made in code with [Remotion](https://www.remotion.dev), Python and ffmpeg. The skill is plain Markdown and scripts, so any agent that can read files and run commands can use it: Claude Code, Codex, Cursor, Gemini CLI and others.

## What it can make

| Style | Best for |
|---|---|
| Product launch film | Announcing software or a big feature |
| Narrated ad | Convincing one kind of buyer |
| Brand film | Feeling before features |
| Vertical reel | Instagram, TikTok, Shorts, a series |
| Silent detail film | A crafted product whose sound is part of it |
| Kinetic-type promo | A teaser with nothing to show yet |
| Place and footage ad | Homes, land, shops, travel, physical products |
| Feature demo | Release notes, docs, a README |

## Examples

Three launches by the author of this repository. The skill grew out of making films like these. Click a picture to watch, with sound.

| [![Clack: a typewriter carriage on cream paper, under the words Six papers to type on](examples/clack.jpg)](https://www.linkedin.com/posts/rajputshashank_every-key-lands-like-ink-clack-https-activity-7542837854461317120-QZsK) | [![YouNode: the word Self-hosted over a dark wall of app screens](examples/younode.jpg)](https://www.linkedin.com/posts/rajputshashank_what-if-that-old-device-you-dont-use-could-activity-7539558865814777856-aSf-) | [![CostOp: end card reading Take control of your SaaS spend](examples/costop.jpg)](https://www.linkedin.com/posts/rajputshashank_costop-activity-7521944250012491776-4-C3) |
|---|---|---|
| **[Clack](https://www.linkedin.com/posts/rajputshashank_every-key-lands-like-ink-clack-https-activity-7542837854461317120-QZsK)**, 0:30<br>A typewriter in your browser | **[YouNode](https://www.linkedin.com/posts/rajputshashank_what-if-that-old-device-you-dont-use-could-activity-7539558865814777856-aSf-)**, 1:22<br>An old device becomes your own server | **[CostOp](https://www.linkedin.com/posts/rajputshashank_costop-activity-7521944250012491776-4-C3)**, 0:45<br>One place for software spending |
| [Silent detail film](skills/motion-video/styles/detail-film.md) | [Product launch film](skills/motion-video/styles/product-launch.md) | [Narrated ad](skills/motion-video/styles/narrated-ad.md) |
| Notice how it opens on one detail, then pulls back to the whole page | Notice how each scene shows one thing the product does | Notice how the problem comes first and the product answers it |

The films, their sound, names and pictures belong to their owners and are not covered by this repository's MIT licence.

## Install

**Any agent**, with the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add rajputshashank003/motion_graphics_video_skill
```

**Claude Code**, as a plugin:

```
/plugin marketplace add rajputshashank003/motion_graphics_video_skill
/plugin install motion-video@motion-video-skills
```

**By hand:** clone the repository and tell your agent to read `AGENTS.md`, or copy the folders in `skills/` to where your agent keeps its skills (`~/.claude/skills/` for Claude Code).

You also need Node 20+, Python 3.10+ with `numpy`, `ffmpeg`, and Chrome if you want to film a real app. It runs on macOS and Linux; on Windows use WSL. `npm run doctor` in the starter tells you what is missing.

| Skill | What it does |
|---|---|
| [motion-video](skills/motion-video/SKILL.md) | Makes the video |
| [video-review](skills/video-review/SKILL.md) | Lets an agent look at a video, find a glitch or study an example |
| [loop-engineering](skills/loop-engineering/SKILL.md) | Keeps improving any work until it is what you asked for |

## Use

> Make a 30 second launch video for this project.

> Here is a video I like and three screenshots. Make a vertical ad with a narrator.

## What happens

1. **Questions.** All optional:
   - images, a live URL or a screen recording
   - whether the agent is in the product's own repository, so it can film the real app itself
   - an ElevenLabs key, if you want a generated voice
   - example videos to learn from
   - any video or audio you have the rights to and want used exactly as it is
   - audience, length, shape, style and ending
2. **Plan.** Script, scenes, look, motion and sound, with the proof for every claim.
3. **Review loop.** Your wishes become a "Done means" list that can be checked. A director, writer, design engineer, sound designer, QA, first-time viewer and your stand-in review the plan against it. It is fixed and sent round again until all of them pass the same version. Then you approve it.
4. **Trailer.** 3 to 5 seconds at 4K 60 fps, so you can see and hear what is coming and say what you prefer.
5. **Film.** Built on one clock, so cuts, key presses and words land with their sounds.
6. **Checks, then the crew again.** Glitched frames, camera smoothness, typing sync and loudness are measured. Then up to 15 seats (director, editor, motion designer, art director, marketing lead, a skeptic and more) judge the finished film and suggest fixes. The agent fixes what is right, renders only the part that changed, and repeats until every seat passes and every line of your list is met with proof.

## Try the starter without an agent

```bash
cp -R skills/motion-video/template my-video && cd my-video
npm install
python3 -m venv .venv && source .venv/bin/activate && pip install numpy
npm run doctor       # is anything missing?
npm run audio        # makes the music and sound effects
npm run dev          # opens the preview
npm run trailer      # out/trailer.mp4, 4K 60 fps
npm run render       # out/film.mp4
```

## Good to know

- **Keys** live in `.env`, which git ignores. No key is needed unless you want a generated voice.
- **Music and effects** are written in code, so there is nothing to license. The composer has four styles, and [a music guide](skills/motion-video/references/music.md) teaches the agent to study a track it can't hear, write a new one and check it.
- **Examples are for learning.** The skill takes pace and structure from them, never their music, footage or characters.
- **Remotion** is free for individuals and small companies; larger ones need [a licence](https://www.remotion.dev/license).

## It improves as people use it

When your agent finds a bug in the skill or learns something useful while making your video, it asks whether you'd like to send that back as a pull request. Nothing is sent without your yes. You see the title, description and diff first, and nothing about your project goes in.

Fixes, new styles and lessons by hand are just as welcome: start with [CONTRIBUTING.md](CONTRIBUTING.md). [summary.md](summary.md) says what every file is for.

[MIT licensed](LICENSE). [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md)
