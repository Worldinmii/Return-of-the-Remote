# Build plan

From "a Sprite that answers one question" to "the demo works", by **Saturday night**.
A few hours each day. Tick a box when its "done when" is true.

## Thursday: the heart of it

- [x] **1. Remember and Find by typing.** A simple chat page on the Sprite
  replaces the test page. "I put the passport in the top dresser drawer" is
  saved as an item and a location. "Wheres my pasport" gets the answer, or an
  honest "I don't know".
  *Done when:* the Remember and Find tests in the README pass.
- [x] **2. The wise-mentor voice.** Answers come back as a short riddle, then
  the exact spot.
  *Done when:* three answers in a row sound like the mentor and still name the
  right place.

## Friday: the risky part first

- [x] **3. Snap a photo.** Take a photo with the phone, and the page shrinks
  it. The AI lists what it sees, you say where that shelf is, and every item is
  saved there. It's the riskiest step, so it goes first on Friday.
  *Done when:* the Photo test in the README passes on a real shelf.
- [x] **4. Install it like an app.** Home-screen icon on the iPhone.
  *Done when:* it opens from the home screen without the browser bars.
- [ ] **5. Sleep and wake (issue #10).** Learn how long the Sprite takes to
  fall asleep and where to see that it's asleep.
  *Done when:* one practice run where it sleeps, wakes, and still remembers.

## Saturday: ready to submit

- [ ] **6. Demo Sprite for judges.** A second Sprite with a made-up house, its
  own OpenRouter key capped at about $2, and a public web address. Its name must
  **not** start with `return-of-the-remote` (use something like `rotr-demo`),
  or it would match our real connectors and spend our house's key.
  *Done when:* a phone that isn't signed in to Fly.io can use it and finds
  only made-up items.
- [ ] **7. Demo script and video.** Include the sleep-and-wake step, use only
  the demo house, and keep it to 60–90 seconds.
- [ ] **8. Finish line (issue #11).** Bring SETUP.md up to date, run a
  secrets check, make the repo public, do a final README pass, then the public
  post and the entry form.

## If a day goes badly, cut in this order

1. The app icon (step 4)
2. Riddle polish (step 2)
3. All nice-to-haves (Move, List, Forget, and the rest)

**Photo stays.**

## Rules so anyone can run their own copy

- **No keys, passwords or Sprite addresses in the code.** The app looks up its
  connector's web address when it starts, the same way the test page does.
- **The inventory stays on the Sprite, outside the code folder** (for example
  `~/house/inventory.db`). `update-code.sh` replaces the code folder on every
  update, and database files are kept out of git, so real items never end up
  in the repo.
- **Every new setup step goes into [SETUP.md](SETUP.md)** as soon as it's built.
