# Story Studio plugin (maintainer notes)

This repo is a Claude Code **plugin marketplace** with one plugin, `story-studio`.

- **Client page (Start here / Downloads / Help):** https://elevationproject8-glitch.github.io/story-studio-plugin/ (source: `docs/index.html`, GitHub Pages)
- **Install link clients paste into Claude:** https://raw.githubusercontent.com/elevationproject8-glitch/story-studio-plugin/main/INSTALL.md (Claude follows it)
- Longer written guide: [CLIENT-SETUP.md](CLIENT-SETUP.md)

```
.claude-plugin/marketplace.json          marketplace "story-studio-tools"
plugins/story-studio/
  .claude-plugin/plugin.json             version lives here
  skills/story-studio/
    SKILL.md                             workflow + rules Claude follows
    reference/spec-format.md             brand.json + week spec format
    scripts/studio.py                    renderer (stdlib Python + headless Chrome/Edge)
    fonts/                               Figtree (SIL OFL, see OFL.txt)
```

## Publish

1. Create a GitHub repo named `story-studio-plugin` and push this folder to it.
   - **Public repo:** clients need nothing else.
   - **Private repo:** each client needs GitHub access, which is harder for non-technical clients.
2. Published at https://github.com/elevationproject8-glitch/story-studio-plugin (public).
3. Optional: validate the repo with `claude plugin validate ./` and `claude plugin validate ./plugins/story-studio`.

## Ship an update

1. Edit the files you want to change.
2. Bump `version` in `plugins/story-studio/.claude-plugin/plugin.json`. Clients only receive the update when this version changes.
3. Push to GitHub.
4. Clients run `/plugin marketplace update story-studio-tools`.

## Test locally

```
python3 plugins/story-studio/skills/story-studio/scripts/studio.py doctor
python3 plugins/story-studio/skills/story-studio/scripts/studio.py init "/tmp/Story Studio/Test"
```

To render a test week, write a week spec, then run:

```
python3 .../studio.py render "/tmp/Story Studio/Test" weeks/w1.json
```

## Limits

- **Claude Code only (terminal or the desktop app's Code tab).** The renderer needs a real Chrome or Edge on the client's machine. The claude.ai web/chat Skills sandbox is not expected to have one.
- **Photos only.** There are no video stories. Adding video later would need ffmpeg.
- **Drive upload depends on the client's connectors.** It happens only if the client's Claude has a Google Drive connector. Otherwise frames stay in the local `out` folder.
- **The plugin is plain files.** Anyone who installs it can read and copy it. Move rendering to a hosted connector (option C) when you need to protect it or bill for it.
