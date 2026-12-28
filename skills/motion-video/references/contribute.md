# Send back what you learned

This skill gets better when the people using it share what they ran into. After a film is delivered, or when you find a bug here on the way, check whether something is worth sending to the skill's own repository:

**https://github.com/rajputshashank003/motion_graphics_video_skill**

## Keep notes while you work

Whenever something here was wrong, missing or slower than it should be, add a line to `LESSONS.md` in the video project: what happened, why, what fixed it, how you know.

Worth sending:

- a bug in a script, the starter or a command in these guides
- a cause and fix that `troubleshooting.md` doesn't have
- a check that catches a problem the current ones miss
- a style, move or question that clearly made a film better and would help others

Not worth sending: one user's taste, one product's look, a workaround for one machine that you can't explain, or rewording.

## Always ask the user first

Finish their film first. Then ask once, in plain words, and wait for a clear yes:

> While making your video I found something that would improve the skill itself: **[one sentence]**. Shall I open a pull request for it on the skill's public GitHub repository? It would be created from your GitHub account and would contain only this change, nothing about your project. I'll show you the title, description and diff before it goes out.

- No answer, "later" or "no" means no. Don't ask again in the same project, and never open a pull request, issue or fork without a yes.
- If they have no GitHub account or `gh` isn't signed in, offer the finished text and a patch file instead. Don't create an account or handle a password or token.

## After a yes

1. **Look for it first.** `gh pr list --repo rajputshashank003/motion_graphics_video_skill --state all --search "<words>"`, and the same with `gh issue list`. If it is already there, tell the user instead of sending a second one.
2. **Work in a separate clone**, never in the user's project or the installed copy:
   ```bash
   gh repo fork rajputshashank003/motion_graphics_video_skill --clone
   cd motion_graphics_video_skill && git switch -c fix-<short-name>
   ```
   The branch must start with `feat-`, `fix-`, `chore-` or `docs-`. Nothing else is accepted, and a check on the pull request enforces it.
3. **One idea, one pull request.** Make the smallest change that fixes it, in the place `AGENTS.md` names.
4. **Prove it.** Copy the template fresh, show the problem before and its absence after, and run the checks in `AGENTS.md`. If something couldn't be tested, say so.
5. **Take the user out of it.** No product, company or person names, private paths, URLs, screenshots, scripts, voices, keys or media. Use "Your Product" and `example.com`. Read the whole diff once more only for this, including the commit's author name and email, which will be public: let the user choose them.
6. **Show the user** the title, description and diff. Send it when they agree:
   ```bash
   git push -u origin fix-<short-name>
   gh pr create --repo rajputshashank003/motion_graphics_video_skill --title "<title>" --body-file pr.md
   ```
7. Give them the link. Don't merge it and don't push to `main`.

## Title and description

The title says what changes for the next user, in under 70 characters: `fix(recorder): film drags without stutter on slow machines`. It starts with the same word as the branch: `feat`, `fix`, `chore` or `docs`.

The description is written for a reviewer, human or agent, who has none of your context. The repository's pull request template has the same headings:

- **Problem**: what a user sees, and the exact command or step that shows it
- **Cause**: why it happens, with file and line
- **Change**: what is different now, and why here
- **Proof**: commands run and their output, numbers before and after
- **Not tested / risks**: said openly
- **Review these first**: the files or lines where a mistake would hurt most
- **Checklist**: no private data, one idea, checks run, user approved
