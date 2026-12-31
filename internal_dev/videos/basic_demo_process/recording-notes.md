# Live Demo: recording notes

How to record, for every video: [`$General/mac-recorder.md`](<../$General/mac-recorder.md>).
What to film: [proposal](live-demo-video-proposal.md) (its shot list is out of date).

## Before each take

1. Stop the server. Copy `database/db_seeded.sqlite` over `database/db.sqlite`, so the Order numbers and balances start the same.
2. Open a new VS Code window with only the Manager folder (`build_and_test/genai-logic`), and click it.
3. In the Mac's Terminal: `sh record.sh Code live-demo-1 0 1600 900`
4. Press F5, and take the tour in VS Code's own browser. Hide the side bar (Cmd+B) and the panel (Cmd+J): it shows red server messages. Set the zoom (below).

## Browser zoom: To try

At 1280 x 720 and 100% zoom, most pages scroll, so text would look cut off. Measured Dec 29 2026, with 1280 x 720 for the page alone:

| Page | Too tall by |
|---|---|
| 3. A month later, the business changes | 120px |
| 2. How it works | 96px |
| First page (the prompt) | 79px |
| 1. The rules | 73px |
| 1. Add 10 Gadgets | 57px |
| The last page | 47px |

| If the page itself gets | Zoom |
|---|---|
| VS Code at 1600 x 900: about 1550 x 770, estimated | 90% |
| The full 1280 x 720 (`record.sh` with `87`, which leaves off the tabs and address bar) | 85% |
| Less, because the recording includes the tabs and address bar | 75% |

Measure again if the demo's wording changes.

## Self-play, fitted to the voice: Works (Dec 30 2026)

**The voice comes first.** Record it at your own pace; the film is then made to fit. If you record the voice again, there is no need to film again: only steps 2, 4 and 5.

Files are in `self-play/`. Nothing to install, and nothing leaves the Mac.

1. **Record the voice**: any app, one file, a few seconds of silence at each end.
2. **Get the times of the words**: `swiftc -parse-as-library transcribe.swift -o transcribe`, then `./transcribe voice.wav`. (`afconvert -f WAVE -d LEI16@48000 -c 1 in.m4a voice.wav` makes the wav.)
3. **Film**: apply `play-mode.patch` to a private copy with fresh data, and start it. Then `node film.mjs <genai-logic-admin folder> <frames folder> <server address> 3`. About a minute and a half. The 3 is seconds per page: with less, a panel may not finish opening. Make the frames folder first.
4. **Set the times**: in `fit.py`, `CLICK` is the second of the voice recording at which each page's button is pressed. Then `python3 fit.py <frames folder> voice.wav louder.wav`. It holds each page until its words are done, and says when each page appears.
   To open with a picture of a window, as draft 3 does with the agent window: `python opening.py <Docs>/docs/images/basic_demo_process/tour-0-agent-window.png <frames folder> 29.8` (needs Pillow, which the Manager's venv has). It fades to the first page at that second.
   **Callouts:** `python callouts.py <frames folder>`, after the two above. Each line of its list is one callout: from and to (seconds of the voice), the area to keep bright, the words, where they go. Takes about 5 seconds.
5. **Make the mp4**: `frames-to-video.swift <frames folder>/fitted picture.mp4` (about a minute), `afconvert -f m4af -d aac -b 128000 louder.wav voice.m4a`, then `join-sound.swift picture.mp4 voice.m4a out.mp4`. Compile the Swift files as in step 2.
6. **Check**: `stills.swift out.mp4 <folder> 20 53 60 ...` saves the picture at those seconds.

Callouts, what we learned:

- Without them, a dense screen is overwhelming (Val). Each one appears as the voice says it, and the rest of the screen dims slightly.
- **Never cover the text you are talking about.** Draft 8 put a large card over the engine's guarantee, and Val: "ugh". At the high point, light up the page's own words instead: first the promise, then its three reasons one by one, while the voice is silent.
- One at a time, about five words. Yellow marks **Read**, **Trust**, **Maintain** and **proof**. A yellow box or outline is only for AI alone: caution, not stop (Val). So never red, and never yellow around anything of ours.
- If the screen already says it, brighten that area and add no words.
- None while the demo types or runs its live test: the movement is the callout.
- The voice and the callout should use the same words.

Good to know:
- **Re-recording one part of the voice** (draft 11's opening): record it as its own file, reading the whole part so the voice matches, with quiet at both ends. Join it to the first recording at a natural pause. `OPEN` in `times.py` keeps every later time in seconds of the first recording, so no other callout moves; times in the new part are written `intro(seconds)`. The joined file was: opening to 36.3, first recording from 30.2 to 232.8, then 3 seconds of its quiet (0.2 to 3.2) for the added pause.
- **Draft 11's opening**: `opening.py <picture> <frames folder> 35.5 4.1 9.4` (page appears, title card's second line, agent window appears).
- **The opening asks, it doesn't claim**: "What does this do that AI alone doesn't?" The last page answers it. "Governance" comes up as it is said, then Read, Trust, Maintain, With proof.
- **No big callouts, ever** (Val, twice: draft 8's card and draft 11's Governance panel: disruptive to the eye, and they cover what people are looking at). For a main point, use the `key` style: just the key words, small, in blank space, each appearing as it is said and staying for the segment, with no panel and no dimming.
- `opening.py` blanks VS Code's greeting ("Time to lock in, Val") in the agent window picture, because the key words go there.
- **The six pictures on the Docs page** (`Sample-Basic-Process-Tour.md`) come from the same patched copy: `node docs-pictures.mjs <genai-logic-admin folder> <folder> <server address>`, then save each at 1200 x 750 as `tour-*.jpg`.
- **To add a pause**, put the place and its length (3 seconds at most) in `PAUSES` in `times.py`. It uses the recording's own quiet, so the background sound doesn't drop out.
- **To cut words from the voice**, add their start and end to `CUTS` in `times.py`, in the silences on either side. All the other times stay as they are, in seconds of the original recording. Then check that the page still changes in time for the next words.
- **Check that each page has finished moving before it is held**: `python settled.py <frames folder>`, after filming. In draft 4 a code panel was held part-way open for 14 seconds, and only Val noticed.

- `play-mode.patch` only adds `/tour?play`, for filming. **It is not in the product.** All the words on screen are the product's, as of draft 7.
- Submit, approve and ship runs at 1.85x, to fit the words (`SPEED` in `fit.py`).
- It films a plain browser, not VS Code.
- The frames take several hundred MB: delete them once the voice is final.

## Takes

| Date | Settings | Result |
|---|---|---|
| Dec 30 2026, `take1`, 1:56 | VS Code, 1600 x 900, side bar hidden | A test, up to the AI-alone code page. Clear and readable. The first page is about one line too tall, so use 90% zoom. The code page fits |
| Dec 30 2026, `live-demo-draft1.mp4`, 3:35 | Self-play, plain browser, 1600 x 900, 100% zoom | All 11 pages, no errors, everything fits. Waiting for Val's view of the pace |
| Dec 30 2026, `live-demo-draft2.mp4`, 3:45 | Self-play fitted to `basic_demo_process_1.m4a`, voice 4 dB louder | Pages change with the words, checked in 20 stills, not by ear. "AI generated" is said twice at about 3:22. The first page sits still for 50 seconds |
| Dec 30 2026, `live-demo-draft3.mp4`, 3:45 | Draft 2, opening with the agent window for 28 seconds | Shows that business users are part of the story, and fits the first words: "one page of requirements in an AI agent" |
| Dec 30 2026, `live-demo-draft4.mp4`, 3:45 | Draft 3 plus 39 callouts, after Val's slides (Live Demo Tour) | Checked in stills, not by ear |
| Dec 30 2026, `live-demo-draft5.mp4`, 3:45 | Draft 4, with the full AI-alone code on screen from 1:13, not 1:28 | Checked in stills from 1:11 to 1:30 |
| Dec 30 2026, `live-demo-draft6.mp4`, 3:43 | Names the Agent window in the opening. Cuts "Then it asks what only the business knows" (unclear to Val) and its callout | Words read back by transcription, 30 stills checked |
| Dec 30 2026, `live-demo-draft7.mp4`, 3:43 | Filmed again after three wording changes in the demo: "This is the prompt", "This prompt is all you write", "Asked you, where it wasn't sure" | All pages settled, no page errors, 52 stills checked |
| Dec 30 2026, `live-demo-draft8.mp4`, 3:46 | A 3-second pause and the guarantee card at 2:02 (Val: "our QED") | Words read back by transcription, 22 stills checked |
| Dec 30 2026, `live-demo-draft9.mp4`, 3:46 | Draft 8 with the card replaced by highlights on the page's own guarantee text | 20 stills checked |
| Dec 30 2026, `live-demo-draft10.mp4`, 3:44 | Draft 9 without the repeated "AI generated" | Words read back by transcription, 10 stills checked |
| Dec 30 2026, `live-demo-draft11.mp4`, 3:50 | New opening (`opening_1.m4a`): title card, and the Governance panel | Words read back by transcription, 17 stills checked |
| Dec 30 2026, `live-demo-draft12.mp4`, 3:50 | Draft 11 with small key words in place of the Governance panel and the closing banner | Same sound as draft 11; 8 stills of the changed parts checked |
| Dec 30 2026, `live-demo-draft14.mp4`, 3:50 | Draft 12, with "Real systems: 10 to 100 times this" added to the yellow label (there is no draft 13, on purpose) | Same sound as draft 11; 6 stills checked |
