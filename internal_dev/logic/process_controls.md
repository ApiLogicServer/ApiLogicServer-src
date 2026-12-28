# Process controls: built in, not asked for

**Date:** 2026-12-27
**Status:** The training is updated. **The Docs section below is on hold** until a fresh build passes.

A colleague tested `basic_demo_process` and found four problems. One was in the engine: two people could claim the same task (fixed in LogicBank 1.36.06). The other three were things the prompt never mentioned. Users should not have to know to ask, so:

- **The prompt does not change.**
- **The AI builds the controls in,** and lists each one in `ad-libs.md`: `tasks_and_timers.md` 1.7, guards 8-11.
- **Each control gets a test** that tries to get around it.

## To do

1. Build `basic_demo_process` from the **unchanged** prompt, in a fresh AI session. Also check that it creates the `order_shipped` message rule.
2. Try the four attacks on it, and run its tests.
3. Update the sample: rules, tests, ad-libs, and the walkthrough if a step changes. Run the Live Demo again.
4. **Publish the Docs section below.** Page: Process (Tasks), `Logic-Type-Process.md`, after the table in "What's guaranteed".

## Docs section, ready to paste

### Controls you didn't ask for

Requirements for an approval rarely say what happens if the Order changes afterwards, or if people approve their own requests. So these are built in:

- **An Order is locked once it's submitted:** its Items and customer can't change
- **You can't approve your own request**
- **The record can't be rewritten:** who asked, who decided, when and why
- **Only an admin changes the controls:** limits, settings and the process itself

Each is a rule, so it holds on every path. Each is also listed in `ad-libs.md` as an assumption. To change one, say so in your requirements, for example "managers may approve their own Orders under 500".
