# Recording with the Mac's own recorder

What we use now (since Dec 30 2026). No project to set up, so no project size to get wrong.

**The one idea:** a Mac Retina screen draws each point with 2 x 2 pixels. So a **1280 x 720** area on screen is a
**2560 x 1440** recording. Both are 16 x 9, YouTube's shape.

## Steps

| Step | How | Status |
|---|---|---|
| 1. Record | `sh record.sh "Google Chrome" take1` sizes the window, then records it. With no arguments, it explains itself | **Works** (Dec 30 2026, with VS Code) |
| 2. Trim the ends | Open it in QuickTime Player: **Edit > Trim** (Cmd+T) | **To try** |
| 3. Upload | Straight to YouTube, as unlisted first. It should offer 1440p once processed | **To try** |

**By hand instead:** Cmd+Shift+5, **Record Selected Portion**. You have to drag the box to the right size yourself, which is
why there's a script.

## Filming inside VS Code

Val's choice for the Live Demo: it tells developers "this is your own tool".

- **Size (works):** `sh record.sh Code take1 0 1600 900`. It records 3200 x 1800, and text is clear even played at 1280 wide. VS Code's bars take some height, so 1280 x 720 leaves too little for the demo.
- **Use a separate window with only the Manager folder open.** The everyday window also shows the marketing folder, which is
  private, and it isn't what users see.
- **Hide what isn't part of the story:** the AI chat, the terminal (Cmd+J), and the side bar (Cmd+B) once the demo starts.
- **Turn on Do Not Disturb,** so no notification appears in the picture.
- **Minimize every other VS Code window (Cmd+M).** They share the same spot, so switching to one puts it in the video.
- **Check the file list.** Anything private or unrelated in the folder shows in the side bar.

## Adding time and voice, in iMovie: To try

Don't worry about delays while recording. Pause a second or two on each page with the mouse still, and add time afterwards.

1. Trim the ends, and cut any fumbles (**Cmd+B** splits the clip).
2. Record the voice one page at a time (**V**).
3. Where the voice runs longer than the picture, add a **freeze frame** (**Option+F**), and drag it to length. The screen is still
   at those moments, so it doesn't show.

**Check early:** which resolutions **File > Share > File** offers. It may be only 1080p or 4K. Result: *(not checked yet)*

## What it can't do

It records; it doesn't edit. No zooming in, captions or cuts in the middle.

- **Pause-and-read video:** should need only a trim.
- **Short narrated video:** needs zooms and cuts. iMovie is on this Mac. Check that it can export at 1440p before relying on it.

## Will the text be readable?

Zooming the browser out fits more in, but makes the text smaller. Check it at the size people will watch, not full screen.

## Learned

**Dec 30 2026, first take (Live Demo in VS Code, 1:56 long)**

- The first run saves nothing: macOS asks for Screen Recording permission. Allow it, open a new Terminal window, run it again. A second
  prompt ("bypass the system private window picker") then showed in the video's first seconds.
- Reading the steps in another VS Code window put that window in the video. Read them first, or on a phone.
- Going back to Terminal to stop shows the terminal at the end. Trim it.
