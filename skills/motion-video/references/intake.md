# Intake: what to ask

Ask everything in **one** message, say that every question is optional, and give the default next to it. Skip what you already know. If the tool you run in has a question form, use it for the choices and plain text for the rest.

## The message

> A few questions so the video is yours. Skip any of them; I'll use the default.
>
> **What you can give me**
> 1. **Material**: screenshots, images, logo, a live URL, or a screen recording. *(Default: I use what is in this folder.)*
> 2. **The code**: am I in the product's own repository, or can you point me to it? With the code I can run the real app and film it, or rebuild its screens exactly, so you don't have to record anything. *(Default: I check for myself.)*
> 3. **Voice**: do you want a narrator? With an ElevenLabs API key (put it in `video/.env`, not in this chat) I can generate one. You can also send me a recording. *(Default: no voice; music and sound effects carry it.)*
> 4. **Example videos**: any you'd like it to feel like? What do you like about them: the pace, the type, the sound? I learn from these and copy nothing. *(Default: I propose a style.)*
> 5. **Files to use exactly**: is there any video, music, sound effect or voice recording you want **in** the film as it is? Send the file, say where it should go, and confirm that you own it or already have the rights or licence to use it. *(Default: everything is made new.)*
>
> **What it is for**
> 6. **Goal and audience**: who watches, and what should they do or feel at the end?
> 7. **Where it goes**: website, YouTube, X, LinkedIn, Instagram or TikTok, an app store, a stage? This sets the shape. *(Default: 16:9.)*
> 8. **Length**: 15, 30, 60 or 90 seconds? *(Default: 30.)*
> 9. **The ending**: which URL, handle or call to action?
>
> **How it should feel**
> 10. **Style**: calm and premium, fast and playful, dramatic, warm? Dark, light or both?
> 11. **Brand**: colours, fonts, how the name is written and how it is said out loud.
> 12. **Language**: for the voice, and for the text on screen.
> 13. **Music**: composed for this film (upbeat, playful, calm or dramatic), or the track you sent in question 5?
> 14. **Must show, must avoid**: features that matter most, and anything you never want to see or hear.
> 15. **Public or private**: will it be published? That decides which music and images are allowed.
>
> I'll write a short plan first, then show you a 3-5 second trailer in 4K before I build the whole thing.

## What each answer changes

| Answer | What you do |
|---|---|
| In the repository, app runs | Best case. Film the real app with `capture/` ([real-ui.md](real-ui.md)), or import its own components |
| In the repository, app won't run | Rebuild its screens from the real CSS and markup |
| Live URL only | Film the public pages with `capture/`. Ask before going behind a login |
| Screenshots only | Move the camera over stills. Ask for 2x or 3x captures; a 1x screenshot blurs on a push-in |
| Screen recording only | Study it with the `video-review` skill, then rebuild the moments in code. Use the footage itself only if it is sharp and steady |
| Nothing at all | Kinetic type and simple shapes. Don't invent a product UI and present it as real |
| ElevenLabs key | Check credits, list the voices, let the user choose, tell them the character count |
| Own recording | `python3 scripts/voice.py take recording.mp3` |
| No voice | The words go on screen; make the sound design carry the story |
| Example videos | Make contact sheets, measure tempo and cut lengths, write down what to borrow and what not to |
| Files to use exactly | Use them unchanged apart from trimming, level and the cuts the user agrees to. Put them in `public/`, and write file, owner and licence in `PLAN.md`. See "Example or exact?" below |
| 9:16 | Keep text out of the top 12% and bottom 20%, where apps draw their own buttons |

## Example or exact?

Keep the two apart from the first message on, and ask if it isn't clear which one a file is.

| | Example (question 4) | Use exactly (question 5) |
|---|---|---|
| Goes into the film | Never | Yes |
| Kept in | `ref/` (git-ignored) | `public/` |
| What you take | Pace, structure, energy | The file itself |
| Rights | Not needed, nothing is copied | The user confirms they have them |

For a file to use exactly:

- Ask what it is, where it goes, which part to use, and whether it may be trimmed, sped up or ducked under a voice.
- The user's word that they have the rights is enough to go on; write it down with the date. If it plainly belongs to someone else (a chart song, another company's launch film), say once that platforms may mute or remove the video, and offer an original replacement.
- **Audio**: `analyze_track.py` finds its tempo; set `bpm` in `film.json` and cut the film to it. Save music as `public/music.wav` and set `music.style` to `own`, so nothing writes over it. A voice goes through `voice.py take`.
- **Video**: check size and frame rate with `ffprobe`. Play it with `<OffthreadVideo>`, never scaled above its own size at 4K without telling the user it will look soft.
- `public/music.wav`, `public/vo/` and `public/motion/` are git-ignored. Add anything else that isn't meant for the public to `.gitignore`.

## Good defaults

16:9, 30 seconds, 60 fps, 120 bpm, dark with one accent colour from the brand, no voice, original music, English, a still end card with name and URL. Deliver 4K plus 1080p.

## Check before you promise

- `npm run doctor`: programs, packages, disk space and key. Then render one `remotion still`.
- With a key: `python3 scripts/voice.py credits` and `estimate`.
