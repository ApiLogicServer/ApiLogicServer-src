# Proposal: Live Demo videos

> **Out of date (Dec 30 2026):** the shot lists, chapters and timings below describe the earlier, longer Live Tour. The two-video
> idea still stands. Write a new shot list from the current Live Demo once its wording is final. Likely moments: about 200
> lines of AI-written code beside the five rules, and the business change made in one sentence.
>
> **Decided (Dec 30 2026):** a recording of the real demo, inside VS Code, with a voice over it. Not slides. Val played the first
> test take, and it looks fine. Words: [voiceover-script.md](voiceover-script.md).
>
> **Recording:** see [recording-notes.md](recording-notes.md).

**Status:** proposed 12/26/2026. Nothing here is built yet.

**In short:** make two videos from the Live Demo (`samples/basic_demo_process`, `/tour`).

| | Pause and read | Short cut |
|---|---|---|
| **Length** | About 2 minutes | 60-90 seconds |
| **For** | People who want to know how it works | Home page visitors who haven't decided they're interested |
| **Where** | "See It in Six Pictures" page (Docs) | Docs home page |
| **Sound** | Silent; the guide text is on screen | Narrated by a person, ideally Val |
| **Order** | First: it's cheap, and shows which moments belong in the short one | Second, cut from the same recording |

&nbsp;

## Why not put the 2-minute video on the home page?

It would be good there, not outstanding.

**Strong:** it's a real system, not slides. The marker moves across the map, and both balances change at once.

**Weak, for a newcomer:**

- **It opens slowly.** The first screen is a page of requirements. The best moment, moving the Order to Bob, comes about 40 seconds in.
- **It asks for work.** Pausing to read suits someone who is already interested.
- **It's small.** Three panels of text are hard to read in an embedded video, and worse on a phone.
- **It's silent.** Nobody says why any of it matters.

&nbsp;

## Video 1: pause and read (about 2 minutes)

We can't guess how long each viewer needs, so we don't try. The video moves on after a short pause, and viewers press pause when they want to read.

- **Say so up front:** open with a few seconds of "Pause whenever you want to read".
- **Pauses:** 3 seconds per page, enough to notice it and hit pause. 5 seconds on the biggest pages: the five rules, "Now change it", and the summary.
- **Chapters**, if it's on YouTube: Rules, Every change, Approval, Timer.
- **Check on the first take:** players often show controls along the bottom when paused, which could cover some guide text.

&nbsp;

## Video 2: the short cut (60-90 seconds)

1. **The hook:** "One page of requirements. AI built this." Then the running app.
2. **The surprise:** move the Order to Bob, and both balances change. "Nobody wrote code for that."
3. **The motion:** Submit, Approve, Ship, zoomed in on the map as the marker moves.
4. **The close:** "Five rules. What you read is what runs."

Use a person's voice. We tried a computer voice for guiding the demo, and it didn't work.

&nbsp;

## What we'd build first: play mode

Open `/tour?play`, and the tour presses its own buttons, with the pauses above. Start it, then record the screen (Mac: Cmd+Shift+5).

- Every take has the same timing.
- When the tour's wording changes, record it again.
- Normal users never see it.

&nbsp;

## How long the tour takes

Main path, without the two optional extras.

| | Time | Basis |
|---|---|---|
| Runs itself, 3-second pauses | 1:55 | Measured 12/26/2026: 48 seconds of the app working, the rest is 21 pauses |
| A user getting the gist | About 6 minutes | Estimated: about 1,340 words in the guide |
| A user reading everything | About 10 minutes | Estimated: adds the prompt, the rules and the table |

**Related change:** the tour's start page says "About 10 minutes". Change it to "About 6 minutes, or 10 if you read everything".

&nbsp;

## Next steps

1. Add play mode to the tour, and change the start page's time (gold and local sample)
2. Record video 1, and check it paused in the player
3. Put it on the "See It in Six Pictures" page
4. Pick the moments for video 2, record the narration, and put it on the Docs home page
