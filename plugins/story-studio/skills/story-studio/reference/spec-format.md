# Story Studio file formats

## brand.json (one per brand workspace)

```json
{
  "brand": "Andrew & Azaria",
  "handle": "@example",
  "keyword": "DEVOTION",
  "replace": {"FORT": "DEVOTION"},
  "font": {"family": "Figtree", "weight": 800, "google": false, "files": []},
  "text_color": "#ffffff",
  "background": "#000000",
  "bubbles": {
    "white": ["#ffffff", "#000000"],
    "black": ["#000000", "#ffffff"],
    "red":   ["#ff3b5c", "#ffffff"],
    "pink":  ["#ffe3e8", "#000000"]
  },
  "photos_folder": "photos",
  "drive": {"photos_folder_id": "", "output_folder_id": ""},
  "rules": ["Never share someone's reply publicly without permission; blur names."]
}
```

| Field | What it does |
|---|---|
| `replace` | Words in the plan that must never appear on a frame, mapped to what they become. `check` flags any that slip through. |
| `font.family` / `font.weight` | The text font. Figtree 800 is bundled and works offline. |
| `font.google` | Set to `true` to load any Google Font by name. Needs internet when rendering. |
| `font.files` | Your own font files, as `[{"path": "/abs/font.woff2", "weight": 800}]`. |
| `bubbles` | Named bubble colours, each written as `[background, text]`. You can add more names, such as `"gold": ["#d4af37", "#000"]`. |
| `drive` | Google Drive folder IDs, taken from the folder link after `/folders/`. Leave blank if they don't use Drive. |

## Week spec (`weeks/<slug>.json`)

```json
{
  "week": "Week 1 – Name the pain",
  "days": {"Mon": "The Unspoken Thought", "Tue": "Poll Tuesday"},
  "frames": [
    {"id": "Mon-1", "background": "photos/selfie.jpg", "valign": "top",
     "blocks": [{"type": "plain", "text": "Can I say the thing…?", "size": 72}],
     "note": "Plan asks for selfie video; photo used as a stand-in."},
    {"id": "Mon-2", "background": "black",
     "blocks": [{"type": "plain", "text": "Line one.\n\nNew paragraph.", "size": 80}]},
    {"id": "Tue-2", "background": "black",
     "blocks": [{"type": "bubble", "text": "What's weighing on you most?"},
                {"type": "sticker", "sticker": "poll", "label": "POLL\nMoney / Time together"}]},
    {"id": "Tue-6", "background": "black",
     "blocks": [{"type": "bubble", "text": "Results are in.", "color": "red", "size": 74},
                {"type": "bubble", "text": "{{X}}% of you said {{top answer}}."}]}
  ]
}
```

### Frame fields
| Field | Values | Default |
|---|---|---|
| `id` | `Mon-1` … `Sun-9`. The day must come first. The number becomes "Frame N". | required |
| `background` | `"black"`, a hex colour, or a photo path relative to the workspace. | brand background |
| `valign` | Where the text sits: `top`, `center` or `bottom`. | `center` |
| `top` / `bottom` | Safe margins in px. Keep them so Instagram's UI doesn't cover the text. | 260 / 300 |
| `shade` | Darkening over a photo, as `[top, bottom]` opacity. Raise it for busy photos. | `[0.30, 0.55]` |
| `bgpos` | CSS background-position for the photo, for example `"center 30%"`. | `center` |
| `note` | Shown in NOTES.md, for stand-ins and timing like "post that evening". | — |

Add `"allow_repeat": ["Mon-1", "Sun-6"]` at the top level only if the plan deliberately reuses a photo.

### Block types
| Type | Fields | Use for |
|---|---|---|
| `plain` | `text`, `size` (px, 56–110 typical), `align` (`left`/`center`/`right`), `color` | Talk-to-camera lines. Use `\n` for a line break and `\n\n` for a new paragraph. |
| `bubble` | `text`, `color` (a name from `bubbles`), `size`, `align` | Polls, headlines, call to action. Long text wraps with each line in its own bubble. |
| `sticker` | `sticker`, `label`, optional `w`/`h` | An empty spot for the client's sticker. `label` only shows on the guide copy, so put the sticker type and its options there. |
| `spacer` | `h` | Extra vertical space. |

The sticker types and their default sizes (width × height, in px on a 1080-wide canvas) are:

| Sticker | Size |
|---|---|
| `question` | 780×330 |
| `poll` | 780×250 |
| `quiz` | 700×430 |
| `slider` | 700×230 |
| `link` | 700×210 |
| `mention` | 640×170 |
| `countdown` | 700×300 |
| `add_yours` | 700×260 |

### Sizing guide
- About 6–12 words at a time: `plain` size 80–110.
- Up to 25 words: 64–76.
- Longer passages: 56–64. If the text still won't fit at 56, split it over two frames, but only if the plan's wording naturally breaks there, and note it.
- Bubbles: 58–74. The call-to-action keyword (`DM: KEYWORD`) works well at 100–120 in `red`.
