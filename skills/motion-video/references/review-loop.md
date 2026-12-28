# The review loop

One author misses their own mistakes. So the work goes round a crew, gets fixed, and goes round again until nobody has anything left that is worth fixing. This is the engine of the whole skill: **plan it, judge it, fix it, judge it again.**

| Gate | What is judged | When |
|---|---|---|
| **Plan** | `PLAN.md`: script, scene table, motion and sound | Before anything is built |
| **Trailer** | The 3-5 s 4K render | Before it is shown to the user |
| **Film** | Every full render, by the full crew | Before each delivery |

## The loop

```
version = 1
repeat
    every seat reviews the SAME version: PASS, or FIX with a list of suggested fixes
    you, the main agent, read every point and decide: accept, change or decline, with a reason
    fix the cause in the code or the plan
    render again: only the part that changed, or the whole film (table below)
    run the checks; write the log; version += 1
until every seat returns PASS on one and the same version
```

- **Stable** means all seats pass the same version with no blocker or major. A pass on version 2 does not count for version 3.
- **You decide, the crew advises.** Reviewers see one side each, and some suggestions would hurt the film. Decline those and say why; the seat then accepts the reason or raises it once more. A blocker can't be declined, only fixed or shown to be wrong with evidence.
- **No polite passes.** In round 1 each seat names the three weakest things, even if it then passes.
- **No endless polishing.** A seat may reopen something it passed only if a later change broke it.
- **Preferences win.** What the user said in the intake, or about the trailer, beats any seat.
- **Limits.** Usually 2 to 4 rounds are enough. After 5, what is left is a matter of taste: show the user the open points with your recommendation and let them decide. Never claim that everyone passed when they didn't.

## The crew

The **core six** sit at every gate. For the finished film, add the **film crew**.

| Core seat | Asks |
|---|---|
| **Director** | Is there one idea? Would I keep watching after 3 seconds? Does each scene earn its place and lead to the next? Is there quiet before the big moment? What would I cut? |
| **Writer** | Can each line be said in one breath? Could only this product say it? Is every claim true and shown? Do voice and screen add to each other instead of repeating? |
| **Design engineer** | Does the UI match the real product: fonts, colours, spacing, states? Does everything enter from somewhere and leave somewhere? Does the layout hold in every shape we deliver? |
| **Sound designer** | Does each cut, click and landing sit on a beat or a word? One sound per visible key? Is there silence where it matters? What would annoy on the third viewing? |
| **QA** | Facts, not taste. Every check in [quality.md](quality.md), every sheet, every word spelled right, every intake answer honoured. Private data? Rights? Flashes? Reports numbers |
| **First-time viewer** | Knows nothing. Says in one sentence what the product does and what to do next. If that is wrong, the film is wrong |

| Film crew | Asks |
|---|---|
| **Editor** | Is any shot a beat too long or too short? Do cuts land on the music? Does the eye know where to look after each one? Does the middle sag? |
| **Motion designer** | Do eases and overlaps feel natural? Any stutter, pop, or thing that stops dead? Does it feel like one hand made it? |
| **Art director** | Colour, light, type and spacing in every still. Would each frame work as a poster? Does it look like this brand, or like a template? |
| **UI/UX designer** | Can someone follow the product step by step? Is the control being used obvious? Readable on a phone? |
| **Marketing lead** | Is the benefit clear to the buyer in 10 seconds? Is there one call to action? Would I pay to show this? Does it suit where it will be posted? |
| **Brand owner** | Name, logo, tone and colours right? Anything the company would be embarrassed by? |
| **Accessibility reviewer** | Contrast, reading time, meaning without sound, flashing, captions when there is a voice |
| **The skeptic** | A tired viewer with a thumb ready to scroll. Names the exact second they would leave, and why |

Add a seat when the subject needs one: a language checker, a 3D or illustration artist, someone who knows the culture, faith or profession shown. For a 10-second demo the core six are enough; say which seats you left out.

## What the seats get for a film

A seat that hasn't looked can't pass. Prepare once per version and give everyone the same set:

- the contact sheets from `check_film.py` (every scene, 2 frames a second)
- zoomed sheets of each transition and fast moment, at 15-30 frames a second
- full-size stills of the important frames
- the numbers: `check_film.py`, `cam_track.py`, `sync_check.py`
- the scene table with times, the cue list, and the user's preferences

Nobody in the crew can hear. The sound seat works from cue times, levels, `analyze_track.py` and `check_music.py` on `public/music.wav`, and says so. Ask the user to listen.

## What a seat returns

```
SEAT: editor        VERSION: 2        VERDICT: FIX
- [major] 11.5-13.0 s: the answer holds for 1.5 s after it can be read, and the middle sags.
  Fix: cut to the wall one beat earlier (`demo` 14 -> 12 beats).
- [minor] 20.1 s: the URL lands two frames after the chord. Fix: start it on beat('end', 2).
```

Every point needs a time, what is wrong, and a fix. "Make it pop" is not a review. **Blocker**: false, broken, illegible or not allowed. **Major**: a viewer would notice. **Minor**: only we would.

## Fix the part or the whole

| What changed | Render |
|---|---|
| One or a few broken frames | `python3 scripts/patch_frames.py Film out/film.mp4 1234` |
| The picture inside one scene; same length, same sounds | `python3 scripts/rerender_part.py Film out/film.mp4 out/film-v3.mp4 11.5 13.2` |
| A sound, its time, the music or the voice | The whole film |
| A scene's length, the order, the tempo | The whole film, and `npm run audio` first |
| Shared code: `kit.tsx`, fonts, colours, `film.json` | The whole film |
| The idea or the script | Back to the plan gate |

Start and end a part a few frames outside the change. Then look at both seams and run `check_film.py`. During the rounds work at 1080p. When everyone has passed, render the 4K master in full, run the checks again, and have QA look at that file: it is the one the user gets.

## When seats disagree

Truth beats everything. Then the user's stated preference. Then clarity over beauty, and beauty over cleverness. If two seats still pull apart, the director's seat breaks the tie and the log says why.

## How to run the seats

- **If your tool can start separate agents and the user is fine with that**, give each seat its own agent, side by side. Pass it the version, the material, the intake answers and its row above, but not your reasoning or the other seats' answers. Tell the user first that this uses more tokens. Reviewers only report; you alone change files.
- **Otherwise do it yourself, one seat at a time.** Finish one seat's written list before starting the next, and look again from the top each time. Never write one blended review: it always passes.

## The log

Keep it in `REVIEW.md` next to the plan, so a later session knows what has been settled:

```
## Film v2 -> v3
| Seat | Verdict | Points | Decision |
|---|---|---|---|
| Editor | FIX | Answer holds 1.5 s too long | Accepted: demo is 12 beats, full render |
| Art director | FIX | Wants a gradient on the title | Declined: user asked for flat colour |
| QA | PASS | 0 glitches, -14.1 LUFS, 98% of keys within 25 ms | |
Stable: no (9 of 14 pass)
```

Tell the user in one or two lines what the crew changed and how many rounds it took. They don't need the whole log unless they ask.
