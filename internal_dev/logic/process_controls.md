# Process controls: built in, not asked for

**Date:** 2026-12-27
**Status:** The fresh build passed on 2026-12-27, and is now the sample. The Docs section is in `Logic-Type-Process.md`, to be pushed with the release.

A colleague tested `basic_demo_process` and found four problems. One was in the engine: two people could claim the same task (fixed in LogicBank 1.36.06). The other three were things the prompt never mentioned. Users should not have to know to ask, so:

- **The prompt does not change.**
- **The AI builds the controls in,** and lists each one in `ad-libs.md`: `tasks_and_timers.md` 1.7, guards 8-11.
- **Each control gets a test** that tries to get around it.

## Done

- The fresh build added guards 8-11 and `order_shipped` with no change to the prompt, and refused the four attacks.
- It showed two gaps in the wording of the guards, fixed in `tasks_and_timers.md` 1.8: Items could be swapped if the total stayed the same, and someone could approve an Order they had entered if another person submitted it.
- It was not a fully blind test: the session had read a memory about these attacks.

## Docs section, ready to paste

### Controls you didn't ask for

Requirements for an approval rarely say what happens if the Order changes afterwards, or if people approve their own requests. So these are built in:

- **An Order is locked once it's submitted:** its Items and customer can't change
- **You can't approve your own request**
- **The record can't be rewritten:** who asked, who decided, when and why
- **Only an admin changes the controls:** limits, settings and the process itself

Each is a rule, so it holds on every path. Each is also listed in `ad-libs.md` as an assumption. To change one, say so in your requirements, for example "managers may approve their own Orders under 500".
