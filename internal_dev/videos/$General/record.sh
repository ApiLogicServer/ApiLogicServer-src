#!/bin/sh
# Records a Mac app's window with the Mac's own recorder, at YouTube's shape. Run with no arguments for help.

if [ $# -eq 0 ]; then
  cat <<'HELP'

Sets an app's window to an exact size, and records just that area.

   sh record.sh "Google Chrome" take1        the whole window, tabs and all
   sh record.sh "Google Chrome" take1 87     only the page: leaves off the top 87
                                             (tabs and address bar; adjust to fit)
   sh record.sh Code take1 0 1600 900        VS Code, larger: its bars need the room

It takes the app's front window: click the one you want to film first.
Run this from the Mac's Terminal, not from the window you're filming.

To stop: go back to this terminal (Cmd+Tab), and press Control-C. Trim the end later.
Saved in ~/Movies, for example ~/Movies/take1.mov. It never replaces a file.

Why: a Retina screen draws each point with 2 x 2 pixels, so 1280 x 720 records as
2560 x 1440. That is YouTube's shape (16 x 9), so there is nothing to resize later.
Any size works if it is 16 x 9. Larger fits more in, but text looks smaller.

The first time, macOS asks for two permissions for your terminal:
System Settings > Privacy & Security > Accessibility, and Screen Recording.

HELP
  exit 0
fi

app="$1"; name="${2:-take}"; top="${3:-0}"; w="${4:-1280}"; h="${5:-720}"
out="$HOME/Movies/$name.mov"
if [ -e "$out" ]; then echo "$out already exists: choose another name"; exit 1; fi

msg=$(sh "$(dirname "$0")/size_window.sh" "$app" "$w" $((h + top))) || exit 1
echo "$msg"
case "$msg" in *" is now "*) ;; *) exit 1 ;; esac      # wrong size, or not running: don't record

echo "Recording. To stop: come back to this terminal, and press Control-C."
osascript -e 'on run argv' -e 'tell application "System Events" to set frontmost of process (item 1 of argv) to true' -e 'end run' "$app" >/dev/null 2>&1
trap ':' INT                                            # Control-C stops the recording, not this script
screencapture -v -R"100,$((60 + top)),$w,$h" "$out"  # 100,60 is where size_window.sh puts the window
if [ -e "$out" ]; then echo "Saved $out"; else echo "Nothing was saved: check the Screen Recording permission"; exit 1; fi
