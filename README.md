# 📺 Return of the Remote

*Where's my crap? An AI agent that remembers where you put things, so you don't have to.*

> These ARE the keys you're looking for.

**Personality:** a wise old mentor. Calm, patient, and a little mysterious, it
answers in short riddles with the words in an unusual order, then always gives
you the exact spot. *"Lost, your keys are not. Only forgotten. In the kitchen
they rest, beneath the takeout menus."*

Built for **Fly.io Hacksgiving 2026** by Raul Limon, mentored by James Strang.

---

## The problem

Some of us lose things. Constantly. Keys, the good scissors, the passport, the
HDMI cable, the Christmas lights. The stuff is *somewhere* in the house, but the
memory of where we put it is gone.

## The idea

A friendly AI agent you talk to (by text, or voice) that keeps track of what's in
your house and where it lives.

- **Tell it:** "I put the spare car key in the kitchen junk drawer."
- **Ask it later:** "Where's the spare car key?"
  → "Kitchen, junk drawer. You put it there on Nov 23."

It runs on a **Fly.io Sprite**: a small persistent computer for an AI agent. The
Sprite keeps the agent's memory (the house inventory) on its disk, sleeps when
nobody's using it, and wakes up with everything still where it was.

## What it should do (MVP for the hackathon)

1. **Remember** — add an item and its location in plain language
   ("winter boots → basement, blue bin on the left shelf").
   *Done when:* I tell it where I put something, close the app, open it again
   the next day, and it still knows.
2. **Find** — ask "where is X?" and get an answer, even with fuzzy wording
   ("where's my passport" finds "passport + birth certificates folder").
   *Done when:* I ask with different words or a misspelling ("wheres my pasport")
   and it still finds the passport, and says so honestly when it doesn't know.
3. 📸 **Snap a photo** of a shelf or bin, and the agent lists what it sees and
   saves each item to that spot.
   *Done when:* I photograph a real shelf in my house, it saves at least most of
   the items on it, and then Find can answer "where's the ___?" for one of them.

## Nice-to-haves (if we have time)

- **Move** — "I moved the drill to the garage" updates the location.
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
   stored on the Sprite.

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

## Rough plan

| Step | What | Who |
|------|------|-----|
| 1 | Create repo, add James as collaborator | me |
| 2 | Set up Fly.io account + first Sprite | |
| 3 | Simple storage for items/locations (JSON or SQLite) | |
| 4 | AI agent that turns chat into add/find/move/list actions | |
| 5 | Simple web or chat page to talk to it | |
| 6 | Load a demo house with fun items | |
| 7 | Practice the demo | |

## Demo script idea

1. "I just put my passport in the top drawer of the bedroom dresser."
2. "Also, the Christmas lights are in the garage, red tote on the top shelf."
3. *(time passes...)*
4. "Uh oh, where's my passport?!" → agent answers instantly. 🎉

