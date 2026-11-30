---
name: story-studio
description: Turns an Instagram story plan (PDF, doc or pasted text) into ready-to-post 1080x1920 story frames in the brand's own text style, with empty spots left for stickers (polls, question boxes, links) and a sticker-guide copy of each. Use when the user wants to make, build, render or update Instagram stories, a story sequence, or a week of stories, or to set up Story Studio for their brand.
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/studio.py *)
---

# Story Studio

You turn a client's story plan into finished Instagram story frames. The client adds stickers by hand when posting, so every sticker spot is left empty on the frame and outlined on a separate "sticker guide" copy.

The renderer is `${CLAUDE_SKILL_DIR}/scripts/studio.py`. It uses only the Python standard library plus Chrome, Edge, Chromium or Brave, already installed and run headless. The frame format is in `${CLAUDE_SKILL_DIR}/reference/spec-format.md`; read it before writing a week spec.

## Non-negotiables

1. **Never invent copy.** Frame text comes word for word from the client's plan. Change it only for the brand's `replace` list (for example, the plan says `FORT` and the brand keyword is `DEVOTION`).
2. **Mark anything only the client can supply as a fill-in.** That covers poll results, numbers, names, dates and links. Wrap it in `{{double braces}}` so it renders as a yellow marker and is listed in NOTES.md. Never make up a number.
3. **Never put sticker content on the frame.** Use a `sticker` block for every poll, question box, quiz, slider, link, mention, countdown or "add yours".
4. **Flag stand-ins.** If the plan calls for video, a selfie or a specific shot and you use a still photo instead, add a `note` saying so.
5. **Follow the brand's `rules`** in `brand.json`, for example posting rules from the plan or words to avoid.

## Step 0 — Find the brand workspace

Each brand has a folder holding a `brand.json`. The default location is `~/Story Studio/<Brand name>/`.
- Look for `~/Story Studio/*/brand.json`.
- If there's exactly one, use it.
- If there are several, ask which brand.
- If there are none, run **Setup**.

## Setup (first time only)

1. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/studio.py doctor`.
   - Fix what you can for them, one plain sentence per step:
     - `python3` missing on Mac: run `xcode-select --install` and tell them to click **Install** in the pop-up.
     - `python3` missing on Windows: offer to run `winget install -e --id Python.Python.3.12`.
     - No browser: Edge is already on every Windows PC. On a Mac, ask them to install Google Chrome from https://www.google.com/chrome/.
   - Run doctor again until it prints `READY`.
2. Ask the client these questions in one short message. Defaults are in brackets.
   - Brand or account name, and Instagram handle.
   - DM keyword for their call to action, if they have one.
   - Any words in their plans that should always be swapped for something else, such as an old keyword.
   - Text style:
     - Default: bold white text, plus rounded white, red and pink text bubbles, close to Instagram's "Classic" font.
     - If they want something else, ask for a Google Font name and hex colours, or ask them to share a screenshot of stories they like and match it.
   - Where their photos are [the `photos` folder in their workspace]. They can drop photos there, or share a Google Drive folder link if Google Drive is connected.
   - Where finished frames should go [the `out` folder in their workspace]. A Google Drive folder link is optional.
   - Rules from their content plan to always follow. Optional.
3. Create the workspace:
   ```
   python3 ${CLAUDE_SKILL_DIR}/scripts/studio.py init "~/Story Studio/<Brand>"
   ```
   Expand `~` to the real home path.
4. Edit `brand.json` with their answers. Fields are described in `reference/spec-format.md`.
   - Choosing a Google Font: set `font.family` and `"google": true`.
   - Choosing custom colours: replace the `bubbles` entries. The format is `name: [background, text]`.
5. Make a 2–3 frame test spec: one plain frame, one bubble frame and one sticker frame, using their keyword. Render it and show them the preview so they can approve the look before any real week is built.

## Building a week

1. **Read the plan.** Note each day's theme and every frame's exact text, sticker, and visual direction.
2. **Look at the photos** in the photos folder, using the Read tool on the image files.
   - Pick a fitting photo for each frame the plan calls for.
   - Never use the same photo twice in one week.
   - Text sits at the top by default. Use `valign: "bottom"` when faces are near the top of the photo.
3. **Write the spec** to `weeks/<week-slug>.json`, following `reference/spec-format.md`.
   - Frame ids are `Mon-1`, `Mon-2` … `Sun-n`, in posting order.
   - Use `days` to name each day's theme.
   - Default visual rhythm:
     - plain white text on black for "talk to camera" style days;
     - bubbles for polls and interactive days;
     - a `red` bubble for headlines, labels and the DM call to action;
     - `pink` for secondary lines.
   - Follow the plan wherever it says otherwise.
4. **Check the spec:** `studio.py check "<workspace>" weeks/<slug>.json`. Fix every problem it lists.
5. **Render:** `studio.py render "<workspace>" weeks/<slug>.json`.
6. **Review your own output.** Open each `PREVIEW` contact sheet it prints with the Read tool and look for:
   - text overflowing or running into a sticker spot;
   - text over a face;
   - a too-busy photo behind white text;
   - repeated-looking shots.

   Fix the spec and re-render only the frames that need it by adding their ids, for example `... Mon-3 Thu-1`.
7. **Deliver.**
   - Frames are in `out/<week title>/<n Day – Theme>/Frame N.png`. Each frame that has a sticker also gets `Frame N – sticker guide.png`.
   - If the client gave a Google Drive output folder and a Google Drive tool is available:
     1. Mirror the same week, day and file structure there.
     2. Upload `NOTES.md` as a "READ FIRST" doc.
     3. List the folders to confirm every file arrived.
   - If no Drive tool is available, tell them where the folder is.
8. **Report back briefly:** frame count per week, then the fill-ins and notes from NOTES.md as a short list of what they need to send you or check.

## Updating

- **New wording or fill-in values:** edit the spec and re-render only those frame ids. Replace the same files in Drive; don't make duplicates.
- **A new version of the plan:** move the old `out/<week>` folder into `out/_archive/` rather than deleting it, then rebuild.

## Troubleshooting

| Message | Fix |
|---|---|
| `NO_BROWSER` | Ask the client to install Google Chrome. Or set `STORY_STUDIO_BROWSER` to the browser's full path. |
| Fonts look plain | The Google Font name may be misspelled, or the machine is offline. Bundled Figtree always works offline. |
| `photo not found` | Paths in the spec are relative to the workspace folder, for example `photos/beach.jpg`. |
