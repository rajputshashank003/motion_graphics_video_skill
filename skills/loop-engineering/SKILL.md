---
name: loop-engineering
description: Keep working on something until it really is what the user wanted - turn their words into a checkable "done means" list, make it, judge it with separate reviewers and real evidence, fix the causes, and go round again until every line is proven. Use for creative or open-ended work where the first version is never right (videos, designs, writing, interfaces), when the user says "keep going until it's perfect", "don't stop until it works", "loop until done" or "make the agents review it", and when a result keeps coming back with the same complaint.
---

# Loop engineering

A first version is a guess. What makes the last one good is the loop between them. A bad loop polishes whatever the agent happens to notice and stops when it is tired. A good loop knows **what done means, how to see it, and when to stop**.

```
1 CONTRACT   the user's words -> a list of checkable lines
2 MAKE       the smallest version that can be judged
3 LOOK       evidence for every line: open it, run it, measure it
4 JUDGE      separate reviewers; each line is MET, NOT MET, CAN'T TELL or ASK THE USER
5 DECIDE     met? deliver. Not met? find the cause of the worst gap
6 FIX        change the cause, only what needs changing        -> back to 3
```

## 1. The contract: what done means

Before making anything, collect every wish the user has expressed: the request, answers, examples, corrections, things they disliked. Write each as a line somebody else could check, and keep their words beside it:

```markdown
# Done means (version 1)
| # | The user's words | Done when | How I will see it | State |
|---|---|---|---|---|
| 1 | "make it feel premium" | One accent colour, two typefaces at most, nothing pops in without motion | Stills of each scene; art director | |
| 2 | "typing sound is off" | 95% of key sounds within 25 ms of their letter | sync_check.py | |
| 3 | "30 seconds" | 28-32 s | ffprobe | |
| 4 | (not said, assumed) | Readable on a phone | Stills at 400 px wide | |
Not wanted: whoosh sounds on cuts; invented numbers.
```

- **Translate feelings into signs.** "Premium", "fun" or "clean" can't be checked. Ask what they would point at, or show two versions and let them choose. Mark your own guesses as assumed.
- **Use the user's example** when there is one: name the three qualities that make it work, and compare with those.
- Show the list when you show the plan. Correcting a line costs nothing now.
- **The list belongs to the user.** Every new message from them may add or change a line. You may never drop or soften one to make it pass. If a line turns out to be impossible, say so and ask.

## 2. Make something that can be judged

Make the riskiest part first, small and at real quality: one scene, one screen, one page. A rough version of everything hides the problems that matter. Show it early: ten seconds of the user's reaction is worth more than ten rounds among agents.

## 3. Look at the real thing

Judge the output, never the code or your memory of it. Open the image, run the app, read the page as a stranger. Measure what can be measured. A line with no evidence is CAN'T TELL, never MET. Look for a way to see it. If only a person can judge it (how music feels, whether a joke lands), mark it ASK THE USER: it doesn't hold up the loop, and you put it to them with the result.

**Test the test.** Before trusting a check, run it on a version you know is bad. If it passes that one, it is blind: build another.

## 4. Judge with other eyes

- **One reviewer per point of view**, never one mixed review. Pick those who would be in the room for this kind of work: maker, editor, designer, expert, tester, the person who pays, a stranger. The `motion-video` skill has a ready crew for video.
- **Always include the user's stand-in.** They hold only the contract, the user's own messages and the result. They answer one question: *"If I had written these messages, would I say yes, this is it? What would I complain about first?"*
- Reviewers get the output and the evidence, not your explanation of why it is good. They report; only you change things.
- Separate agents are best, if your tool has them and the user is fine with the cost. Otherwise take the seats yourself, one at a time, each list finished before the next is begun.
- Each point says **where, what is wrong, how to fix it, which line of the contract it breaks**. A point that breaks no line is taste: do it if it is cheap, or add a line and ask.

**Scores** help to see progress over many rounds. Give each area a weight and a 1-10 score with words for what 4, 6, 8 and 10 mean. Set a floor for every area as well as a total, because an average hides the one thing that is broken. Points come first, scores after, and a score without evidence counts for nothing.

## 5. Decide

Read every point. Accept it, change it or decline it with a reason. Then work on the worst gap first: false or broken, then a line that isn't met, then what a user would notice, then what only makers see.

**Find the cause.** Say in one sentence *why* it is wrong before you touch it. If you can't, measure more. Fixing what you see instead of why it happens is how the same complaint returns three drafts in a row.

## 6. Fix, and go round again

- Change as little as possible, one cause at a time, so you know what helped.
- Remake only the part that changed.
- Keep every version, so you can always go back.

### Never break one thing to fix another

1. **Before** the fix, write down what already works: the lines that are MET, with their numbers, and stills or outputs of the parts nearby.
2. Ask what else uses the thing you are about to change. A shared file, colour or timing reaches further than the spot you are looking at.
3. **After** the fix, check the whole list again, not only the line you fixed, and compare with what you wrote down.
4. If a line that was MET no longer is, the fix is not finished. **Undo it** and find another way; don't stack a second fix on top to hide the damage.
5. A round counts as better only if something new is met **and** nothing was lost.

## When to stop

**Done:** every line is MET with evidence or marked ASK THE USER, on one and the same version, no reviewer has a blocker or major point, and the user's stand-in says yes. Then give it to the user. **Only the user can say it is what they wanted**; if they come back with a change, it becomes a new line and the loop goes on.

**Stop and ask** instead of going round again when:

| You see | It means | Do |
|---|---|---|
| The same line fails twice after a fix | You fixed the symptom | Stop fixing. Measure, find the cause, try another approach |
| Three rounds without more lines met | The approach is at its limit | Show the best version, say what it can't reach, offer a different way |
| Two lines pull against each other | The user has to choose | Show both, recommend one |
| Reviewers only have taste left | It is done | Deliver, and mention the open points |
| Five rounds, and it still isn't there | Something is wrong with the loop itself | Don't start round six. Repair the loop, below |
| The agreed money or time is used up | Limits exist to be kept | Show the best version with an honest list, and ask |

### After five rounds: repair the loop

Most work is right within two to four rounds. If five weren't enough, a sixth of the same kind won't be either. The fault is no longer in the work but in how it is being made or judged. Stop changing the work and look for that fault first:

| Suspect | How to test it | Repair |
|---|---|---|
| **The contract** | Can two people read a line differently? Do two lines contradict each other? | Rewrite it with the user |
| **The check** | Run it on a version you know is bad, and on one you know is good. Does it tell them apart? | Build one that does |
| **A reviewer** | Do they ask for something new each round, contradict themselves, or give points without evidence? | Give them the contract and evidence again, or a fresh reviewer |
| **You, the maker** | Read the log: the same kind of fix again and again? Did you never state a cause? Are you working from memory instead of the real output? | Start with fresh eyes: a new agent, or read everything again from the top |
| **A hidden bug** | Does the output change at all when you change the source? Is an old file, cache or wrong version being shown? | Fix the tool first |
| **The material** | Is the input itself too small, too blurry or wrong? | Get better material |
| **The approach** | Could this way reach the goal even if everything went right? | Choose another way, and prove it on the smallest part |

Name the fault in one sentence, show the evidence, repair it, and note it in the log. Then start a new count from the last good version. Aim for what the user really wanted; tiredness is no reason to lower the bar. If it is still stuck after a second five, stop and go to the user with what you found, the best version, and two ways forward.

If the fault was in this skill, that is a lesson worth sending back.

Agree on limits before starting if rounds cost money, credits or much time. A loop doesn't widen what you may do: publishing, paying, deleting or sending still needs a yes each time.

## Keep a log

A few lines a round in `LOOP.md`, so a later session doesn't start from zero:

```markdown
## Round 3 (v3 -> v4)
Met: 9 of 11. Before: 8.
Worst gap: line 2, keys sound late. Cause: the sound file starts with 40 ms of silence. Fix: trimmed it.
Declined: "add a gradient" (contract line 5: flat colour).
Next: line 7, the end card is up for 2 s, wanted 3.
```

If neither "Met" nor the score rises, the loop isn't working. Read the table above.

## Tell the user

One or two lines: what is met, what isn't, what you couldn't check, how many rounds it took. Never write "perfect", and never say everyone passed when someone didn't.
