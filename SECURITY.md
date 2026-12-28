# Security

**Found a weakness?** Please don't describe it in a public issue. Use "Report a vulnerability" on the repository's Security tab. If that button isn't there, open an issue that only says you have a security report, and the maintainer will arrange a private channel.

Only the newest version on `main` gets fixes.

## What these skills do on your computer

- They run Node, Python, ffmpeg and a browser, and write into the video folder.
- The scripts go online for three things: `npm install`, fonts from Google Fonts while rendering, and ElevenLabs if you add a key. Your key is read from `.env`, sent only to ElevenLabs, and never printed.
- `ELEVENLABS_API_BASE` changes where voice requests, key included, are sent. It exists for tests. Leave it unset.
- `capture/` opens the address you give it. Use a demo account: whatever is on screen ends up in the film.
- Skills are instructions that an agent follows with your permissions. Read them before installing, here and anywhere else.

## If a key gets out

Delete it in your ElevenLabs account first, then clean up the repository. Removing it from the latest commit isn't enough.
