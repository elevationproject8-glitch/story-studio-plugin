#!/usr/bin/env python3
"""Story Studio — turns a week spec (JSON) into 1080x1920 Instagram story frames.

Standard library only. Rendering uses a Chromium-based browser already on the
machine (Chrome, Edge, Chromium or Brave) in headless mode.

Commands
  python3 studio.py doctor                         check Python + browser
  python3 studio.py init  <brand-folder>           create a brand workspace
  python3 studio.py check <brand-folder> <spec>    lint a week spec, list fill-ins
  python3 studio.py render <brand-folder> <spec> [frame-id ...]

<spec> is a path to a week JSON (absolute, or relative to the brand folder).
Output goes to <brand-folder>/out/<week title>/<n Day – Theme>/Frame N.png
"""
import html, json, os, platform, re, shutil, subprocess, sys, tempfile, urllib.parse
from concurrent.futures import ThreadPoolExecutor

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Sticker placeholder sizes (px on a 1080-wide canvas).
STICKERS = {
    "question": (780, 330), "poll": (780, 250), "quiz": (700, 430), "slider": (700, 230),
    "link": (700, 210), "mention": (640, 170), "countdown": (700, 300), "add_yours": (700, 260),
}

DEFAULT_BRAND = {
    "brand": "Your Brand",
    "handle": "@yourhandle",
    "keyword": "KEYWORD",
    "replace": {},
    "font": {"family": "Figtree", "weight": 800, "google": False, "files": []},
    "text_color": "#ffffff",
    "background": "#000000",
    "bubbles": {
        "white": ["#ffffff", "#000000"],
        "black": ["#000000", "#ffffff"],
        "red": ["#ff3b5c", "#ffffff"],
        "pink": ["#ffe3e8", "#000000"],
    },
    "photos_folder": "photos",
    "drive": {"photos_folder_id": "", "output_folder_id": ""},
    "rules": [],
}


# --------------------------------------------------------------------------- browser
def find_browser():
    env = os.environ.get("STORY_STUDIO_BROWSER")
    if env and os.path.exists(env):
        return env
    system = platform.system()
    candidates = []
    if system == "Darwin":
        for app, binary in [("Google Chrome", "Google Chrome"), ("Chromium", "Chromium"),
                            ("Microsoft Edge", "Microsoft Edge"), ("Brave Browser", "Brave Browser")]:
            for root in ("/Applications", os.path.expanduser("~/Applications")):
                candidates.append(f"{root}/{app}.app/Contents/MacOS/{binary}")
    elif system == "Windows":
        roots = [os.environ.get(k, "") for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
        for r in filter(None, roots):
            candidates += [os.path.join(r, "Google", "Chrome", "Application", "chrome.exe"),
                           os.path.join(r, "Microsoft", "Edge", "Application", "msedge.exe"),
                           os.path.join(r, "BraveSoftware", "Brave-Browser", "Application", "brave.exe")]
    for c in candidates:
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                 "microsoft-edge", "brave-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    return None


def need_browser():
    b = find_browser()
    if not b:
        sys.exit("NO_BROWSER: Story Studio needs Google Chrome (or Edge/Chromium/Brave) installed. "
                 "Install Chrome from https://www.google.com/chrome/ and run again, or set "
                 "STORY_STUDIO_BROWSER to the browser's full path.")
    return b


def file_url(path):
    path = os.path.abspath(path)
    if platform.system() == "Windows":
        return "file:///" + urllib.parse.quote(path.replace("\\", "/"))
    return "file://" + urllib.parse.quote(path)


def shoot(browser, markup, out_png, size=(W, H), workdir=None):
    fd, tmp = tempfile.mkstemp(suffix=".html", dir=workdir)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(markup)
    try:
        subprocess.run([browser, "--headless=new", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--disable-gpu", "--no-first-run", "--force-device-scale-factor=1",
                        "--virtual-time-budget=5000", f"--window-size={size[0]},{size[1]}",
                        f"--screenshot={out_png}", file_url(tmp)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    finally:
        os.remove(tmp)


# --------------------------------------------------------------------------- brand + spec
def load_brand(brand_dir):
    p = os.path.join(brand_dir, "brand.json")
    if not os.path.exists(p):
        sys.exit(f"NO_BRAND: {p} not found. Run setup first (studio.py init <folder>).")
    brand = json.load(open(p, encoding="utf-8"))
    merged = json.loads(json.dumps(DEFAULT_BRAND))
    for k, v in brand.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k].update(v)
        else:
            merged[k] = v
    return merged


def load_spec(brand_dir, spec_path):
    if not os.path.isabs(spec_path) and not os.path.exists(spec_path):
        spec_path = os.path.join(brand_dir, spec_path)
    return json.load(open(spec_path, encoding="utf-8"))


def day_of(fid):
    return fid.split("-")[0]


def day_folder(spec, day):
    theme = spec.get("days", {}).get(day, "")
    n = DAYS.index(day) + 1 if day in DAYS else 0
    return f"{n} {day}" + (f" – {theme}" if theme else "")


def frame_no(fid):
    return fid.split("-", 1)[1] if "-" in fid else fid


def safe(name):
    return re.sub(r'[\\/:*?"<>|]', "-", name).strip()


def week_dir(brand_dir, spec):
    return os.path.join(brand_dir, "out", safe(spec.get("week", "Week")))


# --------------------------------------------------------------------------- html
def font_css(brand):
    f = brand["font"]
    fam = f.get("family", "Figtree")
    if f.get("google"):
        q = urllib.parse.quote(fam)
        return f"@import url('https://fonts.googleapis.com/css2?family={q}:wght@400;600;700;800;900&display=block');"
    files = f.get("files") or []
    if not files and fam == "Figtree":
        files = [{"path": os.path.join(SKILL_DIR, "fonts", f"Figtree-{w}.woff2"), "weight": w} for w in (600, 800, 900)]
    out = ""
    for ff in files:
        out += (f"@font-face{{font-family:'{fam}';font-weight:{ff.get('weight', 800)};"
                f"src:url('{file_url(ff['path'])}');}}\n")
    return out


def esc(s):
    return re.sub(r'\{\{(.*?)\}\}', r'<mark class="fill">\1</mark>', html.escape(s))


def block_html(b, brand, guide):
    kind = b.get("type", "plain")
    if kind == "sticker":
        w, h = STICKERS.get(b["sticker"], (700, 250))
        w, h = b.get("w", w), b.get("h", h)
        label = esc(b.get("label", b["sticker"].upper())) if guide else ""
        fs = min(40, max(26, h // 6))
        return f'<div class="slot" style="width:{w}px;height:{h}px;font-size:{fs}px">{label}</div>'
    if kind == "spacer":
        return f'<div style="height:{b.get("h", 80)}px"></div>'
    size = b.get("size", 64)
    if kind == "plain":
        align = b.get("align", "left")
        color = b.get("color", brand["text_color"])
        paras = "".join(f"<p>{esc(p)}</p>" for p in b["text"].split("\n\n"))
        return f'<div class="plain" style="text-align:{align};font-size:{size}px;color:{color}">{paras}</div>'
    if kind == "bubble":
        bg, fg = brand["bubbles"].get(b.get("color", "white"), ["#ffffff", "#000000"])
        align = b.get("align", "center")
        return (f'<div class="bubblewrap" style="text-align:{align};font-size:{size}px">'
                f'<span class="bubble" style="background:{bg};color:{fg}">{esc(b["text"])}</span></div>')
    raise ValueError(f"unknown block type {kind!r}")


def page_html(frame, brand, brand_dir, guide):
    fam, weight = brand["font"].get("family", "Figtree"), brand["font"].get("weight", 800)
    bg = frame.get("background", brand["background"])
    if bg == "black":
        bg = "#000000"
    if bg.startswith("#"):
        bg_html = f'<div class="bg" style="background:{bg}"></div>'
    else:
        path = bg if os.path.isabs(bg) else os.path.join(brand_dir, bg)
        a, b = frame.get("shade", (0.30, 0.55))
        if frame.get("valign") == "bottom":
            grad = f"linear-gradient(rgba(0,0,0,{a*0.5}) 0%, rgba(0,0,0,{a}) 45%, rgba(0,0,0,{b+0.15}) 100%)"
        else:
            grad = f"linear-gradient(rgba(0,0,0,{a}), rgba(0,0,0,{b}))"
        bg_html = (f'<div class="bg" style="background-image:url(\'{file_url(path)}\');'
                   f'background-position:{frame.get("bgpos", "center")}"></div>'
                   f'<div class="bg" style="background:{grad}"></div>')
    blocks = "".join(block_html(b, brand, guide) for b in frame["blocks"])
    justify = {"top": "flex-start", "center": "center", "bottom": "flex-end"}[frame.get("valign", "center")]
    css = f"""{font_css(brand)}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#000; }}
body {{ font-family:'{fam}', -apple-system, 'Segoe UI', sans-serif; color:#fff; position:relative; }}
.bg {{ position:absolute; inset:0; background-size:cover; background-position:center; }}
mark.fill {{ background:#ffd400; color:#000; padding:.04em .2em; border-radius:.18em;
  -webkit-box-decoration-break:clone; box-decoration-break:clone; text-shadow:none; }}
.stack {{ position:absolute; left:0; right:0; top:{frame.get("top", 260)}px; bottom:{frame.get("bottom", 300)}px;
  display:flex; flex-direction:column; justify-content:{justify}; gap:56px; padding:0 56px; }}
.plain {{ font-weight:{weight}; line-height:1.17; letter-spacing:-0.5px; white-space:pre-line;
  text-shadow:0 1px 6px rgba(0,0,0,.35); }}
.plain p + p {{ margin-top:0.85em; }}
.bubblewrap {{ line-height:1.38; text-wrap:balance; }}
.bubble {{ font-weight:{weight}; letter-spacing:-0.5px; padding:.2em .36em; border-radius:.26em;
  -webkit-box-decoration-break:clone; box-decoration-break:clone; white-space:pre-line; }}
.slot {{ align-self:center; border-radius:28px; }}
.guide .slot {{ border:5px dashed #00e0ff; background:rgba(0,224,255,.10); display:flex; align-items:center;
  justify-content:center; text-align:center; color:#00e0ff; font:700 40px/1.25 sans-serif; padding:20px;
  white-space:pre-line; }}
"""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head>'
            f'<body class="{"guide" if guide else ""}">{bg_html}<div class="stack">{blocks}</div></body></html>')


# --------------------------------------------------------------------------- check
def check(brand_dir, spec, brand):
    problems, fills, notes = [], [], []
    seen_ids, photo_use = set(), {}
    for fr in spec.get("frames", []):
        fid = fr.get("id", "?")
        if fid in seen_ids:
            problems.append(f"{fid}: duplicate frame id")
        seen_ids.add(fid)
        if day_of(fid) not in DAYS:
            problems.append(f"{fid}: id must look like Mon-1, Tue-3 …")
        bg = fr.get("background", "#000000")
        if not (bg == "black" or bg.startswith("#")):
            path = bg if os.path.isabs(bg) else os.path.join(brand_dir, bg)
            if not os.path.exists(path):
                problems.append(f"{fid}: photo not found: {bg}")
            photo_use.setdefault(bg, []).append(fid)
        for b in fr.get("blocks", []):
            t = b.get("text", "") + " " + b.get("label", "")
            for old in brand.get("replace", {}):
                if re.search(rf"\b{re.escape(old)}\b", t):
                    problems.append(f"{fid}: still says {old!r} — should be {brand['replace'][old]!r}")
            if b.get("type") == "bubble" and b.get("color", "white") not in brand["bubbles"]:
                problems.append(f"{fid}: unknown bubble colour {b.get('color')!r}")
            if b.get("type") == "sticker" and b.get("sticker") not in STICKERS:
                problems.append(f"{fid}: unknown sticker {b.get('sticker')!r}")
            for m in re.findall(r"\{\{(.*?)\}\}", b.get("text", "")):
                fills.append(f"{fid}: {m}")
        if fr.get("note"):
            notes.append(f"{fid}: {fr['note']}")
    for bg, ids in photo_use.items():
        if len(ids) > 1 and not all(i in spec.get("allow_repeat", []) for i in ids):
            problems.append(f"same photo used on {', '.join(ids)}: {bg}")
    return problems, fills, notes


def write_notes(brand_dir, spec, fills, notes):
    d = week_dir(brand_dir, spec)
    os.makedirs(d, exist_ok=True)
    lines = [f"# {spec.get('week', 'Week')} — check before posting\n"]
    if fills:
        lines.append("## Fill-ins (yellow on the frames)\n")
        lines += [f"- {x}" for x in fills]
    if notes:
        lines.append("\n## Notes\n")
        lines += [f"- {x}" for x in notes]
    if not fills and not notes:
        lines.append("Nothing to fill in.")
    p = os.path.join(d, "NOTES.md")
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return p


# --------------------------------------------------------------------------- render
def contact_sheets(browser, spec, wdir):
    out = []
    for day in DAYS:
        ids = [f["id"] for f in spec["frames"] if day_of(f["id"]) == day]
        if not ids:
            continue
        ddir = os.path.join(wdir, day_folder(spec, day))
        cells = ""
        for fid in ids:
            n = frame_no(fid)
            g = os.path.join(ddir, f"Frame {n} – sticker guide.png")
            src = g if os.path.exists(g) else os.path.join(ddir, f"Frame {n}.png")
            cells += f"<div><img src='{file_url(src)}'><p>{html.escape(fid)}</p></div>"
        markup = ("<html><body style='margin:0;background:#555;padding:10px;font:18px sans-serif;color:#fff'>"
                  f"<div class=row>{cells}</div><style>.row{{display:flex;gap:10px}}"
                  "img{width:300px;height:533px;display:block}p{margin:2px 0}</style></body></html>")
        pdir = os.path.join(wdir, "_preview")
        os.makedirs(pdir, exist_ok=True)
        png = os.path.join(pdir, f"{day}.png")
        shoot(browser, markup, png, (len(ids) * 310 + 20, 585), pdir)
        out.append(png)
    return out


def render(brand_dir, spec_path, only):
    brand = load_brand(brand_dir)
    spec = load_spec(brand_dir, spec_path)
    problems, fills, notes = check(brand_dir, spec, brand)
    if problems:
        print("WARNINGS:\n  " + "\n  ".join(problems))
    browser = need_browser()
    wdir = week_dir(brand_dir, spec)
    jobs = []
    for fr in spec["frames"]:
        if only and fr["id"] not in only:
            continue
        ddir = os.path.join(wdir, day_folder(spec, day_of(fr["id"])))
        os.makedirs(ddir, exist_ok=True)
        n = frame_no(fr["id"])
        jobs.append((page_html(fr, brand, brand_dir, False), os.path.join(ddir, f"Frame {n}.png")))
        if any(b.get("type") == "sticker" for b in fr["blocks"]):
            jobs.append((page_html(fr, brand, brand_dir, True), os.path.join(ddir, f"Frame {n} – sticker guide.png")))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: shoot(browser, j[0], j[1], workdir=wdir), jobs))
    notes_path = write_notes(brand_dir, spec, fills, notes)
    sheets = contact_sheets(browser, spec, wdir)
    print(f"RENDERED {len(jobs)} images -> {wdir}")
    print(f"NOTES {notes_path}")
    for s in sheets:
        print(f"PREVIEW {s}")
    if fills:
        print("FILL-INS:\n  " + "\n  ".join(fills))


# --------------------------------------------------------------------------- init / doctor
def init(brand_dir):
    os.makedirs(brand_dir, exist_ok=True)
    for sub in ("photos", "plans", "weeks", "out"):
        os.makedirs(os.path.join(brand_dir, sub), exist_ok=True)
    p = os.path.join(brand_dir, "brand.json")
    if not os.path.exists(p):
        json.dump(DEFAULT_BRAND, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"CREATED {p}")
    else:
        print(f"EXISTS {p}")
    print(f"WORKSPACE {os.path.abspath(brand_dir)}")


def doctor():
    ok = True
    print(f"python {platform.python_version()} on {platform.system()}")
    if sys.version_info < (3, 8):
        print("PROBLEM: Python 3.8 or newer is needed."); ok = False
    b = find_browser()
    print(f"browser {b or 'NOT FOUND'}")
    if not b:
        ok = False
        print("PROBLEM: install Google Chrome from https://www.google.com/chrome/")
    else:
        d = tempfile.mkdtemp()
        out = os.path.join(d, "test.png")
        try:
            shoot(b, "<html><body style='background:#f00'></body></html>", out, (200, 200), d)
            print("test render ok" if os.path.exists(out) else "PROBLEM: test render produced no file")
            ok = ok and os.path.exists(out)
        except Exception as e:
            print(f"PROBLEM: test render failed: {e}"); ok = False
        shutil.rmtree(d, ignore_errors=True)
    print("READY" if ok else "NOT READY")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return
    cmd = a[0]
    if cmd == "doctor":
        doctor()
    elif cmd == "init" and len(a) == 2:
        init(a[1])
    elif cmd == "check" and len(a) == 3:
        brand = load_brand(a[1])
        problems, fills, notes = check(a[1], load_spec(a[1], a[2]), brand)
        print("OK" if not problems else "PROBLEMS:\n  " + "\n  ".join(problems))
        if fills:
            print("FILL-INS:\n  " + "\n  ".join(fills))
        if notes:
            print("NOTES:\n  " + "\n  ".join(notes))
    elif cmd == "render" and len(a) >= 3:
        render(a[1], a[2], set(a[3:]))
    else:
        print(__doc__); sys.exit(2)


if __name__ == "__main__":
    main()
