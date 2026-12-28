---
name: video-review
description: Watch a video by turning it into contact sheets, then zoom in frame by frame. Use when someone sends a screen recording, a phone clip or a reference film, says "see the video" or "it glitches at 0:32", or wants to know how an example video is put together. To make a video, use motion-video.
---

# Video review

You can't play a video, but you can read images. Turn it into grids of frames, look, then zoom into the moment that matters. Needs `ffmpeg`.

```bash
scripts/frames.sh <video> <out_dir> overview                              # 3 frames a second, 40 a sheet
scripts/frames.sh <video> <out_dir> zoom <start_s> <dur_s> [fps] [w:h:x:y] # one moment, optionally cropped
```

(The path is relative to this skill's folder.) Frames run left to right, then down. In the overview, frame *n* (counting from 0) is at *n*/3 seconds. A zoom sheet holds 40 frames, so keep `dur × fps` at 40 or less.

## Finding a problem

1. Overview first: note what happens, and roughly when.
2. Zoom at 30-60 fps, cropped to the part that matters.
3. Say what you see frame by frame: "frame 9: the sheet has grown but its top hasn't moved; frame 10: the page shows through below it". That turns "it glitches" into a cause.
4. Reproduce it, measure it, fix it, measure again. Report both numbers.

Clues: a jump back for one frame at the end of an animation is a finish flash. The same picture for many frames after a tap is slow work on the main thread. A black part in a single frame is a dropped layer. If every frame looks fine but it feels rough, the camera moves unevenly: use `cam_track.py` from the `motion-video` skill.

## Studying a reference film

Write down: length and shape; where each cut falls; average shot length; tempo and where the music stops (`analyze_track.py` in `motion-video`); type styles and how words enter; camera moves; colours; what repeats; how it opens and ends. Then list what to borrow (qualities) and what not to (music, footage, characters, logos, exact shots).

Recordings are private. Keep the frames in a temporary folder, never in a repository, and don't upload them.
