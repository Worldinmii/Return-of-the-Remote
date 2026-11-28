# Setting up your own copy

How to set up a Sprite for Return of the Remote from scratch. It takes about 30 minutes, almost all of it clicking in a browser. Your copy is fully separate: it has its own Sprite, its own OpenRouter credit, and its own items.

## What you need

- A **Fly.io** account (free plan is fine for the hackathon).
- An **OpenRouter** account with a little credit ($5–10 is plenty for testing).
- Read access to this GitHub repo (or your own fork of it).
- Claude Code with the **Fly.io MCP** (`https://mcp.fly.io`) added and signed in. Claude uses it to create the Sprite and run things on it, so you don't need the `sprite` command-line tool. (That tool has no build for Intel Macs.)

## 1. Create the Sprite

Ask Claude to create a Sprite. Pick a name that starts with something unique to you (ours is `return-of-the-remote`). The connectors below use that name as a "prefix" to decide which Sprites may use them.

Each Sprite gets a private web address like `https://<name>-<id>.sprites.app`. Only signed-in members of your Fly.io organization can open it.

## 2. OpenRouter key, with a spending cap

1. On openrouter.ai: profile picture → **Credits** → add a little credit. If your card is declined, check your bank app for a fraud alert and make sure the ZIP code matches the card.
2. **Keys** → **Create Key**. Give it a clear name and set **Credit limit** to **$5** with **Reset limit** on **N/A**. That way the key can never spend more than $5 in total.
3. Copy the key. Don't paste it anywhere except the next step.

## 3. Connect OpenRouter to the Sprite (the key never touches the Sprite)

1. fly.io/dashboard → **Sprites** → **Connectors** → **Add connector** → **OpenRouter** → paste the key → **Connect**.
2. Open the connector → **Access Configuration**: leave **Allow all sprites** off, set **Name Prefix** to your Sprite's name, then **Save**.

Fly.io stores the key encrypted. The Sprite calls a Fly.io "gateway" web address, and Fly.io adds the key on the way to OpenRouter. If someone got into the Sprite, there would be no key there to steal.

## 4. Connect GitHub to the Sprite (how the code gets there)

1. Same Connectors page → **Add connector** → **GitHub** → approve on GitHub.
2. Open it → **Access Configuration**: **Allow all sprites** off, **Name Prefix** set to your Sprite's name, then **Save**.

Code flows **Mac → GitHub → Sprite**. GitHub is the one true copy. Copy [`sprite/update-code.sh`](sprite/update-code.sh) to `~/update-code.sh` on the Sprite. When run, it downloads the latest `main` branch into `~/Return-of-the-Remote` through the GitHub connector, so no GitHub password lives on the Sprite. If you use your own fork, run it as `REPO=you/your-fork ~/update-code.sh`.

## 5. Check the connectors work

From inside the Sprite, `curl -s https://api.sprites.dev/v1/gateway/list` shows both connectors and their gateway web addresses. If you want a quick one-question check, [`sprite/test-page/server.py`](sprite/test-page/server.py) is a tiny test page that answers one question.

## 6. Run the app

1. Run `~/update-code.sh` to get the latest code onto the Sprite.
2. Ask Claude to "create a service called app that runs `python3 /home/sprite/Return-of-the-Remote/app/server.py` on port 8080." A Sprite can have only one web service, so stop or remove the test page first.
3. Open the Sprite's web address, tell it where something is, and ask for it back.

**Where your items are kept:** `~/house/inventory.db` on the Sprite. That's a small database file, outside the code folder, so `update-code.sh` never touches it and it never goes to GitHub. To keep it somewhere else, set `HOUSE_DB` when starting the app.

After each `update-code.sh`, restart the service so the new code is used.

**Which AI models it uses** (both go through the same OpenRouter connector): `openai/gpt-4o-mini` for chat, and `google/gemini-2.5-flash` for photos, because it's better at naming what's on a shelf. To change them, set `MODEL` or `PHOTO_MODEL` when starting the app.

## 7. Optional: a public demo house (for judges or friends)

Your real house stays private. To let strangers try the app, make a **second** Sprite with made-up items:

1. Create a Sprite whose name does **not** start with your real Sprite's name (ours is `rotr-demo`). Otherwise it would match your real connectors and could spend your real key.
2. Make a **separate** OpenRouter key with a small cap (we used $2, never resets) and add it as a **second** OpenRouter connector with **Name Prefix** set to the demo Sprite's name.
3. Copy the `app/` folder to the demo Sprite (for example to `~/app`) and load the made-up house: `cd ~/app && python3 demo_house.py`.
4. Run it in demo mode: a service called `app` that runs `env DEMO=1 python3 /home/sprite/app/server.py` on port 8080. Demo mode shows "This is a demo house" with things to try.
5. Make its web address public. The dashboard has no switch for this, so on your Mac run `bash sprite/make-public.sh rotr-demo` and paste a Sprites token (Sprites → Tokens) when asked. Delete the token afterwards. To make it private again: `bash sprite/make-public.sh rotr-demo private`.
6. Save a checkpoint once it looks right. If strangers fill it with junk, restore that checkpoint to reset the demo house.
