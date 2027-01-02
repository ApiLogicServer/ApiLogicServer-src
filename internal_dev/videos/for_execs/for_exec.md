`internal_dev/videos/basic_demo_process` is for tech folk.  This is for execs.

## Outline

Same arc as Val's notes (appendix), reordered to open on a pain execs already feel. About 90 seconds; one picture per
beat, and a few seconds of real app screens so it isn't slides.

### The pain (10 s)
* A business team builds an app with AI in an afternoon. IT won't take it over: nobody can say what it does, or trust it.
* Picture: a vibe-built app, then a "who owns this?" moment.

### Why (15 s): concrete, the bugs
* One requirement, built two ways: AI-written code, ~220 lines, with two real bugs (move an order to another customer,
  or an item to another product, and the old one is never adjusted). The same requirement as 5 rules: neither bug.
  Source: `samples/basic_demo_eai/logic/procedural/declarative-vs-procedural-comparison.md`, "The Two Bugs".
* Caption, not argument: you can't govern a guess. So give the AI a target you can govern.
* Bugs (risk) before size: execs own risk; "40x less code" reads as a developer claim. Size can be the subtitle.

### The target (20 s): rules a business person can read
* Requirements become spreadsheet-like rules, not code. Say it in words, not "intermediate target".
* Keeps the business level: people read requirements and rules.
* Complete: the AI lists the guesses it made, for someone to approve.
* Trustworthy: the engine enforces the rules on every change, from every app and agent.
* Picture: the requirement as the traceability report shows it (its 5 statements, then its rules beside them). Use
  the report's own look, so the payoff below can come back to the same picture.

### It's real: the app (10 s), two or three seconds each
* An order refused by the credit check, with the reason.
* The Admin App form hiding the fields that don't apply to that employee type (nobody wrote that screen).
* A work queue on the landing page.
* No code, no IDE.

### Scaled to the org: the system publishes itself (25 s), the payoff
* Business users and IT: each requirement, with its rules and the tests that prove it.
* Audit: a record you can hand an auditor.
* Automatic, so it stays true as the system changes; still useful when the builder is unavailable.
* Closing image, the widest scope: the corporate catalog entry (business terms, where each value comes from), so the
  whole organization can see what it has built.
* Pictures: the same requirement picture as in *The target*, now with a 6th rule the AI added to fill a gap nobody
  wrote down (eg in basic_demo_eai: an item's price can't be typed over, it comes from the product), flagged as a guess
  for someone to approve. Visual memory: same picture, one more line, and that line is the point. Then the catalog entry.

### The ask (10 s)
* One concrete next step, eg "have your team try it on one process".

### Notes
* No acronyms on screen or in voice (RTM, RTR, CE).
* Keep the Analysis.tech paper out: it's internal.
* Reuse the basic_demo_process footage where it fits (the queues, the credit check); the employee-types form comes from
  samples/data_modeling/demo_emp_types.

---

## Appendix - Initial Thoughts

### Same objective: 
1. AI-Alone not succeeding (evidence) - no governance (RTM)
2. GenAI provides governing rules

### Arc
Same basic arc, less detail
1. Problem: AI is fast/simple, help back by governance
2. Pivot: Looking for governance in the wrong places (probabalistic does not lead to gov)
   * We need intermediate target that
      * Preserves AI bus abstraction
      * Complete - gaps filled in (guess)
      * Deterministic Trust
3. Solution: runtime engines that support intermediate target, CE to drive it
   * Bus Rules: RTM
4. Scaled to the Org: RTR
   * Bus Users and IT - record of what the system does
   * Upstream - the corp catalog
