# 📺 Return of the Remote

*Where's my crap? An AI agent that remembers where you put things, so you don't have to.*

> These ARE the keys you're looking for.

**Personality:** a wise old mentor. Calm, patient, and a little mysterious, it
answers in short riddles with the words in an unusual order, then always gives
you the exact spot. *"Lost, your keys are not. Only forgotten. In the kitchen
they rest, beneath the takeout menus."*

Built for **Fly.io Hacksgiving 2026** by Raul Limon, mentored by James Strang.

**▶ Try it:** [rotr-demo-b6xrm.sprites.app](https://rotr-demo-b6xrm.sprites.app), a demo
house where every hiding place is made up. Ask *"wheres the remote"*.

---

## The problem

Some of us lose things. Constantly. Keys, the good scissors, the passport, the
HDMI cable, the Christmas lights. The stuff is *somewhere* in the house, but the
memory of where we put it is gone.

## The idea

A friendly AI agent you chat with that keeps track of what's in your house and
where it lives.

- **Tell it:** "I put the spare car key in the kitchen junk drawer."
- **Ask it later:** "Where's the spare car key?"
  → "Kitchen, junk drawer. You put it there on Nov 23."

It runs on a **Fly.io Sprite**: a small persistent computer for an AI agent. The
Sprite keeps the agent's memory (the house inventory) on its disk, sleeps when
nobody's using it, and wakes up with everything still where it was.

## What it does (all working)

1. ✅ **Remember** — add an item and its location in plain language
   ("winter boots → basement, blue bin on the left shelf").
   *Done when:* I tell it where I put something, close the app, open it again
   the next day, and it still knows.
2. ✅ **Find** — ask "where is X?" and get an answer, even with fuzzy wording
   ("where's my passport" finds "passport + birth certificates folder").
   *Done when:* I ask with different words or a misspelling ("wheres my pasport")
   and it still finds the passport, and says so honestly when it doesn't know.
3. ✅ 📸 **Snap a photo** of a shelf or bin, and the agent lists what it sees and
   saves each item to that spot.
   *Done when:* I photograph a real shelf in my house, it saves at least most of
   the items on it, and then Find can answer "where's the ___?" for one of them.
4. ✅ **Move** — "I moved the drill to the garage" updates the location.
5. ✅ **Install it like an app** on the iPhone home screen.
6. ✅ **Sleeps and wakes** — when you open it, it tells you how long the Sprite
   slept, and still remembers everything.

## Ideas for later

- **List** — "What's in the hall closet?"
- **Forget** — remove items that are gone (lent out, thrown away).
- 🏠 **Rooms → containers → items** structure (House › Basement › Blue bin › Boots).
- 🙋 **Who had it last?** ("James borrowed the ladder").
- 🔁 **"Last seen" reminders** for things you often lose.
- 👨‍👩‍👧 **Shared household** so everyone in the house updates the same list.
- 🎙️ Voice input ("Hey, where are the batteries?").

## Why Sprites fits

- The agent needs a **memory that persists** between conversations → Sprite disk.
- It should be **cheap when idle** → Sprites hibernate when not in use.
- It gets its **own URL** → easy to open on your phone.
- **Checkpoints** → we can snapshot the inventory and roll back if something
  goes wrong during the demo.

## How you talk to it

You chat with it through a web page you can install on your iPhone or Mac like
an app (a progressive web app), served from the Sprite's own web address.
Why: you need it when you're standing somewhere in the house with your phone,
it's just one thing to build, and judges can try it from a link.

## Meeting the Hacksgiving rules

Hacksgiving has two required technical rules. Here's how this project meets them:

1. **The agent runs on a Fly.io Sprite.** The agent and its house inventory
   live on a Sprite, so its memory stays put between conversations.
2. **The agent uses at least one Sprites connector.** It uses the
   **OpenRouter** connector to reach the AI model that understands what you
   tell it ("I put the keys in the junk drawer") and answers your questions.
   The connector keeps the OpenRouter key with Fly.io, so the key is never
   stored on the Sprite. A second connector, **GitHub**, lets the Sprite pull
   new versions of the code from this repo.

## How it works

- A small **Python** web app (no extra libraries) runs as a service on the
  Sprite and serves the chat page.
- The house inventory is a **SQLite** file on the Sprite's disk, kept outside
  the code folder so updates never erase it.
- Each message goes through the OpenRouter connector to an AI model:
  **GPT-4o mini** for chat, **Gemini 2.5 Flash** for photos. The model replies
  with what to save and what to say; the app does the saving.
- When the page opens, the app checks when it was last used and shows the
  "😴 Asleep for…" box.

## Who can find your passport? (security)

The agent is a map to our valuables, so not just anyone should be able to use it.

- **Our real house stays behind Fly.io's login.** The Sprite's web address is
  private: a stranger who opens it lands on a Fly.io sign-in page. Only people
  in our Fly.io organization get through. To give my wife access, I add her
  under **Team**. This costs nothing to build, and it's the strongest of the
  options we looked at (a secret link, a password we build ourselves, or a
  real login).
- **Judges get a separate, public demo Sprite with a made-up house.** It can't
  see our real items, so there's nothing real to find. It gets its own
  OpenRouter key with its own small spending cap, so strangers can only spend
  that.
- **Spending is capped.** Every OpenRouter key has a credit limit. Our house's
  key is capped at $5.
- **Photos go to an AI company.** Before snapping a shelf, check the
  background for mail with our address, documents, or an open safe.

**The demo video uses made-up hiding places.** The video will be public, so we
film the demo house, not our real one.

## Building it

The step-by-step build plan is in [PLAN.md](PLAN.md). To run your own copy, see
[SETUP.md](SETUP.md).

## Demo script (60–90 seconds, made-up hiding places)

1. "I just put my passport in the top drawer of the bedroom dresser."
2. 📸 Snap a shelf in the garage and say "garage, back wall". It lists what it
   saw and saves every item there.
3. Close the app. **The Sprite falls asleep.** After about 30 seconds with
   nobody using it, it pauses. Later it goes into a deep sleep: memory
   switched off, no computer costs, only the files on its disk stay.
4. *(Time really passes. We film again hours later.)* Open the app from the
   home screen. The request wakes the Sprite, and the app shows how long it
   slept: *"😴 Asleep for 3 hours, I was. From deep sleep, I rose. Woke in
   1.6 s, I did. Forgotten, nothing is."*
5. "Uh oh, where's my passport?!" The agent answers right away, from the same
   disk it slept with. 🎉

That's the point of a Sprite: an agent that costs nothing while you're not
using it, but never forgets.

