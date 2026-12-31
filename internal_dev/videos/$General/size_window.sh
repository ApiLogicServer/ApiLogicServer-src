#!/bin/sh
# Sets a Mac app's front window to 1280 x 720, for recording. Run with no arguments for help.

if [ $# -eq 0 ]; then
  cat <<'HELP'

Sets an app's front window to an exact size, before you record it.

   sh size_window.sh "Google Chrome"             1280 x 720
   sh size_window.sh Code                        VS Code
   sh size_window.sh "Google Chrome" 1440 810    another 16 x 9 size

Why 1280 x 720: a Retina screen draws each point with 2 x 2 pixels, so this
window records as 2560 x 1440, which YouTube plays as 1440p.

The size includes the tabs and address bar. The page itself gets less height.

The first time, macOS asks to let your terminal control the computer:
System Settings > Privacy & Security > Accessibility.

HELP
  exit 0
fi

osascript - "$1" "${2:-1280}" "${3:-720}" <<'SCRIPT'
on run argv
  set appName to item 1 of argv
  set w to (item 2 of argv) as integer
  set h to (item 3 of argv) as integer
  tell application "System Events"
    if not (exists process appName) then return appName & " is not running"
    tell process appName
      set position of window 1 to {100, 60}
      set size of window 1 to {w, h}
      set s to size of window 1
    end tell
  end tell
  set got to (item 1 of s as text) & " x " & (item 2 of s as text)
  if (item 1 of s) is w and (item 2 of s) is h then return appName & " is now " & got
  return appName & " is " & got & ", not " & w & " x " & h & ": it may have a minimum size, or not fit the screen"
end run
SCRIPT
