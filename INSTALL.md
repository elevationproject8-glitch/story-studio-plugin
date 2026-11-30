# Installing Story Studio (instructions for Claude)

A client has pasted this link and asked you to install Story Studio. They are usually not technical. Do the work for them, explain each step in one short plain sentence, and ask before anything that needs their approval.

Story Studio is a Claude Code plugin:
- marketplace `story-studio-tools`
- plugin `story-studio`
- GitHub repo `elevationproject8-glitch/story-studio-plugin`

## 1. Install the plugin

**Option A (preferred):** if the `claude` command works in the shell (`claude --version`), run:
```
claude plugin marketplace add elevationproject8-glitch/story-studio-plugin
claude plugin install story-studio@story-studio-tools --scope user
```

**Option B:** if `claude` isn't available, which is common inside the desktop app, add the plugin to the user's Claude settings file instead.
1. Open `~/.claude/settings.json`. Create it with `{}` if it doesn't exist.
2. Merge these keys into it, keeping everything that's already there:
   ```json
   {
     "extraKnownMarketplaces": {
       "story-studio-tools": {
         "source": { "source": "github", "repo": "elevationproject8-glitch/story-studio-plugin" }
       }
     },
     "enabledPlugins": { "story-studio@story-studio-tools": true }
   }
   ```
3. Show the client the change before saving it.

## 2. Check what the computer needs

1. **Python 3.8+.** Run `python3 --version`.
   - **Mac:** if it's missing, or a pop-up asks to install "command line developer tools", tell them to click **Install** and wait. You can trigger the pop-up with `xcode-select --install`.
   - **Windows:** if it's missing, offer to run `winget install -e --id Python.Python.3.12`, then reopen the session.
2. **Google Chrome, Microsoft Edge, Chromium or Brave.** Story Studio draws frames with it, in the background. Edge is already on every Windows PC. On a Mac without Chrome, ask them to install it from https://www.google.com/chrome/.

## 3. Finish

Tell the client:

> Story Studio is installed. Start a **new** session and say: **"Set up Story Studio for me."**

The new session is needed because plugins load when a session starts. In that session the `story-studio` skill takes over: it checks the computer, asks the brand questions and makes sample frames.

## Updating later

If the client says "check for Story Studio updates":
- Option A: run `claude plugin marketplace update story-studio-tools`.
- Option B: in the desktop app, open the plugin manager and click Update, or remove and re-add the marketplace entry.
- Either way, tell them to start a new session afterwards.
