# Story Studio — Setup Guide

Story Studio turns your weekly Instagram story plan into finished, on-brand story frames. You hand Claude your plan and it gives you every frame ready to post. Spots for polls, question boxes and links are left empty, so you add those stickers yourself in Instagram.

Setup takes about 15 minutes and you only do it once.

---

## What you need

- A Mac or Windows computer.
- A paid Claude plan: Pro, Max, Team or Enterprise.
- Your story plan for the week. A PDF, a Google Doc or pasted text all work.
- A handful of photos for your stories.

---

## Step 1 — Install Google Chrome

Story Studio uses Chrome in the background to draw your frames. If you already have Chrome, skip this step.

Download it from **google.com/chrome** and install it like any other app. You don't need to make it your default browser.

## Step 2 — Check Python is installed

**Mac**
1. Open the **Terminal** app. Press ⌘ + Space, type *Terminal*, then press Enter.
2. Type this and press Enter:
   ```
   python3 --version
   ```
3. If you see something like `Python 3.9.6`, you're done.
4. If a pop-up asks to install "command line developer tools", click **Install**, wait for it to finish, then run the command again.

**Windows**
1. Open the **Microsoft Store**, search for **Python 3.12**, and click **Get**.
2. When it's installed, you're done.

## Step 3 — Install Claude Code

1. **Mac:** in Terminal, paste this and press Enter:
   ```
   curl -fsSL https://claude.ai/install.sh | bash
   ```
2. **Windows:** open **PowerShell** from the Start menu, paste this and press Enter:
   ```
   irm https://claude.ai/install.ps1 | iex
   ```
3. Close the window and open a new one. Type `claude` and press Enter.
4. Sign in with your Claude account when asked.

## Step 4 — Add Story Studio

You should now be inside Claude, in the same Terminal or PowerShell window.

1. Type each line below and press Enter after each one:
   ```
   /plugin marketplace add elevationproject8-glitch/story-studio-plugin
   ```
   ```
   /plugin install story-studio@story-studio-tools
   ```
2. When asked where to install it, choose **User** (for you, everywhere). Then confirm.
3. Type `/exit`, then type `claude` to start it again.

Story Studio now works in two places:
- here in the terminal;
- in the **Claude desktop app** under the **Code** tab. Start a new session there.

## Step 5 — Set up your brand (once)

In Claude (terminal or desktop app, Code tab), type:

> Set up Story Studio for my brand.

Claude will check your computer is ready and then ask you a few questions:
- your brand name and Instagram handle;
- your DM keyword, if you use one (for example "DM me GROW");
- your text style. The default is bold white text plus white, red and pink text bubbles. You can name a font and colours, or share a screenshot of stories you like.
- where your photos are. The default is a **photos** folder Claude creates for you.
- any rules from your content plan Claude should always follow.

Claude creates a folder called **Story Studio** in your home folder. In it is a folder for your brand, containing:
- **photos**: drop your story photos in here;
- **plans**: put your weekly plans here (optional);
- **out**: your finished frames appear here.

Claude then makes 2–3 sample frames so you can approve the look. Ask for any changes now.

## Step 6 — Make your stories (every week)

1. Put this week's photos in your brand's **photos** folder.
2. Tell Claude:

   > Here's this week's story plan, build the frames.

   Attach or drag in the PDF, or paste the text.
3. Claude builds every frame and checks them itself. It then tells you:
   - how many frames it made;
   - anything it needs from you. These are highlighted in **yellow** on the frames, for example a poll result you only know after posting.
4. Open **Story Studio › your brand › out › this week**. There's a folder for each day:
   - **Frame 1.png, Frame 2.png …**: post these in order.
   - **Frame N – sticker guide.png**: shows where to place the sticker on that frame. Don't post this one.
   - **NOTES.md**: the checklist of things to fill in or double-check.

**Changing something:** just say it, for example:

> On Tuesday frame 6, it's 64% and "money". Re-do that frame.

---

## Getting updates

When we release an improvement, run this in Claude:
```
/plugin marketplace update story-studio-tools
```

## If something goes wrong

| What you see | What to do |
|---|---|
| "NO_BROWSER" or "needs Google Chrome" | Install Chrome (Step 1), then ask Claude to try again. |
| `python3: command not found` | Redo Step 2. |
| `/plugin` isn't recognised | You're not inside Claude. Type `claude` first. |
| Claude doesn't seem to know Story Studio | Type `/exit`, then start `claude` again. Or ask "use the Story Studio skill". |
| Fonts look wrong | Check the font name with Claude. Google Fonts need an internet connection. |

Still stuck? Contact us and include a screenshot of the message.
