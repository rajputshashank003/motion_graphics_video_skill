# Checking a render

You can't watch a film, but you can look at frames and measure the rest. Do all of this on the final file, every draft.

| Check | How | Good |
|---|---|---|
| Size, colours, gaps, glitches, loudness | `python3 scripts/check_film.py out/film.mp4` | "no problems found". A plain card or silence you meant: `--plain=12.5-13.2`, `--silent` |
| Every scene looks right | Open **every** contact sheet it writes | No blank, cut-off or overlapping text |
| Camera is smooth | `cam_track.py film.mp4 <a> <b>` on each moving stretch, up to 20 s at a time | 0-5 jumps in a push-in. Measure between cuts: they count as jumps, and so does a pointer crossing a nearly empty, still screen. Look before you raise `--max`. "Could be followed in only n%" means it saw too little to judge: that is not a pass |
| Typing matches its sound | `sync_check.py film.mp4 <a> <b> <x y w h>` | 95% within 25 ms, no key without a sound, no sound without a key |
| Music does its job | `python3 scripts/check_music.py` | "no problems found", and the user has listened |
| Voice says the script | `python3 scripts/voice.py verify out/film.mp4` | 95% or more, or it exits with an error; read each difference |
| Fast moments | `ffmpeg -ss 11 -t 0.7 -i film.mp4 -vf "scale=480:-1,tile=6x7" -frames:v 1 zoom.png` | Each frame makes sense |
| It opens on something | `ffmpeg -i film.mp4 -vf "fps=4,scale=480:-1,tile=4x1" -frames:v 1 open.png` | The first picture already shows the subject or words |
| It reads on a phone | `ffmpeg -ss 11 -i film.mp4 -frames:v 1 -vf scale=380:-2 phone.png` for each key scene, seen at actual size | The headline and the one UI detail that matters can be read; if not, push in closer |
| It works muted | Read only the words on the contact sheets, in order | The story and the action still make sense |
| UI is the real UI | Still next to a real screenshot | Same fonts, colours, spacing |
| Words | Read every word on screen aloud | No typos, right name, right URL |

Then the full crew judges the film ([review-loop.md](review-loop.md)). Fix, render the part or the whole, and check **everything** again: a fix in one scene often moves another.

## Reading the numbers

- The scripts exit with an error when their limit is missed. Raise a limit only after looking at the frames, and write down why.
- `check_film.py` reports glitched frames by number: `python3 scripts/patch_frames.py Film out/film.mp4 1234` (add `--scale=2` for a 4K film) renders those again as stills and splices them in. Run the check again afterwards.
- If a metric passes and the user still sees a problem, the metric is wrong. Find one that shows the problem on the bad draft first, then fix until it doesn't. Three drafts were once lost to a repeated-frame counter that could not see judder.
- When the user reports a time ("laggy at 0:32"), reproduce it there with a zoomed sheet and a measurement before changing anything. Name the cause, then fix it.

## Output

- Render at 4K and scale down for 1080p; it is visibly sharper than rendering 1080p. `render_film.sh` does both.
- 60 fps for UI and camera work; 30 fps is enough for calm narrated films and half the render time.
- A minute at 4K 60 can take 30-45 minutes on a laptop. Check at 1080p first, and render long jobs in the background.
- Upload the 4K file to YouTube; 1080p is right for X, LinkedIn and chat apps.
- **Where it goes** changes what to look at:

| Place | Check |
|---|---|
| Reels, TikTok, Shorts | `shape: tall`; text clear of the top 12% and bottom 20%; the hook in the first second |
| LinkedIn, X | Makes sense muted and small; the first frame works as the still |
| YouTube | A thumbnail that reads at 320 px; the 4K file |
| Website hero | Loops without a visible seam, works silent, a small file |

- Renders, generated sound, voice files, recordings and `.env` stay out of git; the template's `.gitignore` sees to it. Back up the voice files yourself.
