# The review loop

One author misses their own mistakes. So the work goes round a crew, gets fixed, and goes round again until nobody has anything left that is worth fixing. This is the engine of the whole skill: **plan it, judge it, fix it, judge it again.**

| Gate | What is judged | When |
|---|---|---|
| **Plan** | `PLAN.md`: script, scene table, motion and sound | Before anything is built. After the crew, **the user** reads the whole script and changes what they like |
| **Trailer** | The 3-5 s 4K render | Before it is shown to the user |
| **Film** | Every full render, by the full crew | Before each delivery |

## First: what does done mean?

The crew judges against **the user's wishes**, not its own taste. In `PLAN.md`, under "Done means", write every wish from the intake, the example videos and later messages as a line that can be checked, with the user's words beside it ("feels premium" -> "one accent colour, nothing appears without motion"). Mark what you assumed. The user sees this list with the plan and with the trailer. Every new comment from them adds or changes a line; you never drop one to make it pass.

At each gate every line is **MET** with evidence, **NOT MET**, or **CAN'T TELL**, which counts as not met until you find a way to see it. If only a person can tell, such as whether the music feels warm, mark it **ASK THE USER**: it doesn't hold up the loop, and it goes into the delivery as a question. The `loop-engineering` skill explains this way of working in full, for any kind of work.

## The loop

```
version = 1
repeat
    every seat reviews the SAME version: PASS, or FIX with a list of suggested fixes
    you, the main agent, read every point and decide: accept, change or decline, with a reason
    fix the cause in the code or the plan
    render again: only the part that changed, or the whole film (table below)
    run the checks; write the log; version += 1
until every seat returns PASS and every "Done means" line is MET (or ASK THE USER), on one and the same version
```

- **Stable** means all seats pass the same version with no blocker or major, and the whole "Done means" list is met. A pass on version 2 does not count for version 3.
- **You decide, the crew advises.** Reviewers see one side each, and some suggestions would hurt the film. Decline those and say why; the seat then accepts the reason or raises it once more. A blocker can't be declined, only fixed or shown to be wrong with evidence.
- **No polite passes.** In round 1 each seat names the three weakest things, even if it then passes.
- **No endless polishing.** A seat may reopen something it passed only if a later change broke it.
- **The approved script is the user's.** Once they have said yes to it, no seat changes a word without asking them.
- **Preferences win.** What the user said in the intake, or about the trailer, beats any seat.
- **Stuck?** If the same point fails twice after a fix, you fixed the symptom: measure and find the cause. If a round meets no more lines than the one before, change the approach.
- **Don't break one thing to fix another.** Before a fix, note what passes now, with numbers and stills of the scenes nearby. Afterwards check everything again. If something that passed no longer does, undo the fix and find another way.
- **Limits.** Usually 2 to 4 rounds are enough. If only taste is left, show the user the open points with your recommendation. If real faults remain after 5 rounds, don't start a sixth: something is wrong with the loop itself. Is a "Done means" line unclear, a check blind, a reviewer moving the goal, an old render being looked at, the recording too poor, the approach wrong? Find it, repair it, then go on from the last good version. If a second five don't get there, take it to the user with what you found. Never claim that everyone passed when they didn't.

## The crew

The **core seven** sit at every gate. For the finished film, add the **film crew**.

| Core seat | Asks |
|---|---|
| **Director** | Is there one idea? Would I keep watching after 3 seconds? Does each scene earn its place and lead to the next? Is there quiet before the big moment? Does one creative idea hold from first frame to last, and does it feel professional? What would I cut? |
| **Writer** | Can each line be said in one breath? Could only this product say it? Is every claim true and shown? Do voice and screen add to each other instead of repeating? |
| **Design engineer** | Does the UI match the real product: fonts, colours, spacing, states? Does everything enter from somewhere and leave somewhere? Does the layout hold in every shape we deliver? |
| **Sound designer** | Does each cut, click and landing sit on a beat or a word? One sound per visible key? Is there silence where it matters? What would annoy on the third viewing? |
| **QA** | Facts, not taste. Every check in [quality.md](quality.md), every sheet, every word spelled right, every intake answer honoured. Goes through the "Claims" table: a claim without a source is a blocker. Clipped or overlapping text, uneven spacing, blank frames, wrong shape or size? Private data? Rights? Flashes? Reports numbers |
| **First-time viewer** | Knows nothing. Says in one sentence what the product does and what to do next, what they remember, what confused them, and whether they'd try it. If the sentence is wrong, the film is wrong |
| **The user's stand-in** | Has only the user's own messages, the "Done means" list and the result. "If I had written these, would I say *yes, this is it*? What would I complain about first?" Goes through the list line by line |

| Film crew | Asks |
|---|---|
| **Editor** | Is any shot a beat too long or too short? Do cuts land on the music? Does the eye know where to look after each one? Does the middle sag? |
| **Motion designer** | What does each movement tell the viewer? Does the same entrance or transition come back so often that it feels like a template? Do eases and overlaps feel natural? Does everything enter and leave naturally? Any stutter, pop, or thing that stops dead? Does it feel like one hand made it? |
| **Art director** | Colour, light, type and spacing in every still. Would each frame work as a poster? Do corners, shadows, buttons, type and spacing stay the same from scene to scene? Does it look like this brand, or like a template? |
| **UI/UX designer** | Can someone follow the product step by step? Is the control being used obvious? Does each zoom, highlight and cursor move help, or only decorate? Is the most important thing the most visible? Readable on a phone? |
| **Marketing lead** | Does the opening earn the next 5 seconds? Is the benefit clear to the buyer in 10? Is there one call to action? Would I pay to show this? Does it suit where it will be posted? |
| **Brand owner** | Name, logo, tone, colours and type right, and the same throughout? Would someone know whose film it is with the logo covered? Anything the company would be embarrassed by? |
| **Accessibility reviewer** | Contrast, reading time, meaning without sound, flashing, captions when there is a voice |
| **The skeptical buyer** | One real kind of buyer, written for this film (below), tired and with a thumb ready to scroll. Names the exact second they would leave, and the doubt the film leaves open |

**Write the buyer before the first round**, from the product, the intake and what the user knows about their customers: who they are, what they use today, what makes them look for something new, what they doubt, how technical they are. "A business owner" is too vague; "runs a six-person shop, does the orders in a spreadsheet on Sunday night, has been burned by an app that lost data" can judge a film. Say which parts you guessed.

**Take the seats the film needs.** The core seven always sit. Of the film crew:

| Film | The seats that matter most |
|---|---|
| Launch film, feature demo | UI/UX designer, motion designer, buyer |
| Narrated ad | Marketing lead, buyer, editor |
| Brand film, place ad | Art director, brand owner, editor |
| Vertical reel | Buyer, editor, accessibility reviewer |
| Detail film, kinetic type | Motion designer, art director, editor |

A film that will be published gets all of them once, at the end. Say which seats you left out.

Add a seat when the subject needs one: a language checker, a 3D or illustration artist, someone who knows the culture, faith or profession shown.

## Scores

Points say what to fix; scores show whether the rounds are getting anywhere. For the trailer and the film, each area gets one score from 1 to 10, given by its seats **after** they have written their points.

| Area | Weight | Scored by |
|---|---|---|
| Creative direction and story | 20% | Director, writer, editor |
| Motion | 15% | Motion designer, design engineer |
| Interface and clarity | 15% | UI/UX designer, accessibility reviewer |
| Marketing | 15% | Marketing lead, skeptical buyer |
| Sound | 10% | Sound designer (from measurements) |
| Brand and look | 10% | Brand owner, art director |
| Technical quality | 10% | QA |
| Audience | 5% | First-time viewer |

The user's stand-in gives no score: they answer yes or no to the "Done means" list, and a no fails the round.

| Score | Means |
|---|---|
| 10 | Nothing to add, and it would hold up next to the best films of its kind |
| 8-9 | Ready. Only details that makers notice |
| 6-7 | Works, but a viewer would feel something is off |
| 4-5 | A clear weakness that people would mention |
| 1-3 | Broken, wrong or misleading |

**A film passes when** there is no blocker or major, every area scores 8 or more, the weighted total is 8.5 or more, and the "Done means" list is met.

- **An area's score is the lowest of its seats' scores**, and the weighted total is made from those.
- **Facts come before scores.** A script that exits with an error nobody has explained in the log, a false claim or a wish not met fails the film, whatever the points say.
- **The average never excuses a weak area.** 9.5 for story can't pay for keys that sound late. That is why each area has its own floor.
- Below 8 needs a point that says what would raise it. No point, no low score. And above 8 needs a frame, a time or a number that shows it.
- Seats score without seeing each other's scores or last round's. If two seats of one area are more than 2 apart, look at the evidence together; don't split the difference.
- Change the weights before the first round if the film calls for it, and leave out areas that don't exist (no interface, no sound), sharing their weight among the rest. Never change them later to make a film pass.
- A rising score with the same open points is flattery. Trust the points.

## What the seats get for a film

A seat that hasn't looked can't pass. Prepare once per version and give everyone the same set:

- the contact sheets from `check_film.py` (every scene, 2 frames a second)
- zoomed sheets of each transition and fast moment, at 15-30 frames a second
- full-size stills of the important frames
- the numbers: `check_film.py`, `cam_track.py`, `sync_check.py`
- the scene table with times, the cue list, and the user's preferences

If your model can take video or sound, give it short clips of each transition and the soundtrack as well. If it can't, nobody in the crew can watch or hear, and the review says so: "judged from stills and measurements". Never write that something was watched or listened to when it wasn't. The sound seat then works from cue times, levels, `analyze_track.py` and `check_music.py` on `public/music.wav`. Ask the user to listen.

## What a seat returns

```
SEAT: editor        VERSION: 2 (film-v2.mp4)        VERDICT: FIX        SCORE: 7
KEEP: the push-in at 8.5 s lands exactly on the beat.
- [major] 11.5-13.0 s: the answer holds for 1.5 s after it can be read, and the middle sags.
  Fix: cut to the wall one beat earlier (`demo` 14 -> 12 beats).
- [minor] 20.1 s: the URL lands two frames after the chord. Fix: start it on beat('end', 2).
```

Every point needs a time, what is wrong, and a fix. "Make it pop" is not a review. **Keep** names what works, so a fix doesn't lose it. Mark a point *taste* when it is a preference: only facts can be blockers. **Blocker**: false, broken, illegible or not allowed. **Major**: a viewer would notice. **Minor**: only we would.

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
- **Otherwise do it yourself, one seat at a time.** Finish one seat's written list before starting the next, and look again from the top each time. Never write one blended review: it always passes. Seats played by one agent are one opinion from several sides, not several opinions: say in the log which way you did it.

## The log

Keep it in `REVIEW.md` next to the plan, so a later session knows what has been settled:

```
## Film v2 -> v3
| Seat | Verdict | Points | Decision |
|---|---|---|---|
| Editor | FIX, 7 | Answer holds 1.5 s too long | Accepted: demo is 12 beats, full render |
| Art director | PASS, 8 | Wants a gradient on the title | Declined: user asked for flat colour |
| QA | PASS, 9 | 0 glitches, -14.1 LUFS, 98% of keys within 25 ms | |
Seats: separate agents, stills and measurements only. Stable: no (9 of 15 pass). Done means: 10 of 12 lines met. Score: 7.9, was 7.1; lowest: creative, 7
```

Tell the user in one or two lines what the crew changed and how many rounds it took. They don't need the whole log unless they ask.
