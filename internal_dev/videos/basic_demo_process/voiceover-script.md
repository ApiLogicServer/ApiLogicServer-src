# basic_demo_process video: voiceover script

For the Live Demo Tour video (Google Vids), one block per slide. Paste each block into its scene's script, rather than
letting Vids generate one.

Audience: home page viewers (CTOs, architects).

Three versions below:

- **Merged (recommended)**: Val's strategic points, in the draft's spoken style. About 45-60 words a slide, 20-25
  seconds spoken; about 3 minutes in all.
- **Val's notes**: as written in the slides' speaker notes (from the PDF export "Live Demo Tour (1).pdf"), verbatim.
- **Claude's draft**: the first spoken version, shorter (35-45 words a slide).

---

## Merged (recommended)

### 1. Prompt

*(Title card. Pause one second at the end.)*

AI can build a system from a prompt. So, what does this do that AI alone doesn't?

*(Agent window.)*

This is one page of requirements, in an AI agent. From it, AI builds an enterprise system: API, logic, security, and
integration.

*(Stress "governance". The word appears as you say it, and stays while Read, Trust, Maintain and With proof appear under it.)*

The question is **governance**. Can you read what it built, trust it, and maintain it? And can others see exactly what it
does, with proof that it's right?

### 2. The page

The requirements ask for three kinds of logic: transactions, a process, and a message to another system. Nothing about
screens or code. The right side explains each step as the demo runs. It runs on your stack: Postgres, SQL Server,
Oracle; and Kafka.

### 3. The running app

The system built this app from the requirements. On the left, we're entering an item on an order. On the right, the
logic behind it: price the order, and check the customer's credit. That logic is where most of the work, and most of the
risk, is. So let's look at it.

### 4. Rules, not code

On the left, the same five requirements as AI alone wrote them: about two hundred lines of tangled code, hard to read. So
GenAI-Logic trains AI to write rules, not code. On the right, the same requirements as five rules, one line each. AI
added a sixth to close a gap, and labeled it.

### 5. Trust

That was the happy path. To be more than a demo, every other path must work too: change a quantity, switch a product,
move the order to another customer. The rules run on all of them, in the right order, and changes propagate. AI alone
missed two. So you can trust the rules. But did AI write the right ones? It filled gaps, so ask it. It lists its
guesses, and flags the ones to check. Human in the loop.

### 6. Maintain

Code generators fail at maintenance: a sea of code you didn't write, and now must change. Here, you change the
requirement. A month later, one sentence. AI adds the column, rebuilds only the affected rules, leaves the others intact,
and reruns all 62 tests.

### 7. Process and integration

Work moves through the organization. Person to person: approvals go to the right people, with a deadline and
escalation. System to system: when the order ships, a Kafka message goes to the shipping company. All from the same
page. Logins, work queues and messaging: an enterprise system, not a demo.

### 8. Evidence

So you can read the rules, trust they run, and maintain them. Now, the evidence. AI generated the tests from the rules,
and ran them: twelve of twelve passed here. A program, not AI, builds the report: each requirement, traced to its rules,
and the tests that prove it. Read it. Trust it. Maintain it.

### Why merged this way

- **Your strategy, my spoken form.** Your notes carry the argument: "well within today's AI" (so governance is the
  point), others see *exactly* what it does, code generators fail at maintenance, AI as your guide, active
  human-in-the-loop, person-to-person and system-to-system from one page. My draft was easier to say aloud but lost
  those. The merge keeps your points and my short sentences.
- **Slide 5 is the longest**, about 30 seconds, because it carries two ideas: trust the engine, then check the AI. Give
  that scene the most time in Vids, or split it in two (the table, then the "what did AI decide" box).
- **Slide 4 says five rules plus a sixth** (what the screen shows). If you keep the "6 Rules" callout, change the
  narration to "six rules: five from the requirements, one AI added".
- **Dropped from your notes:** "the right contains narrative instructions (bottom), and visual context (top)" (slide 2)
  is shortened to one clause: viewers see it. Typos fixed (an enterprise-class, intact, That's, With the system running).

---

## Val's notes (verbatim, from the slides)

### 1

This illustrates creating a enterprise-class system from a prompt.

While this is well within the capabilities of today's AI systems, the focus here is on **governance:**

- Created Software: can you read, trust and maintain it?
- Evidence: others see understand *exactly* what the system does, and is there *proof* this is correct>

### 2

The requirements (on the left) include **Transaction logic**, **Process logic**, and EAI (Enterprise App Integration).

The right contains narrative instructions (bottom), and visual context (top).

### 3

The system created this app from the requirements.

On the left, we are entering a line item for an order.

On the right, we are focused on the logic to price the order, and check the customer's credit.

### 4

The diagram upper right visualizes what happened when we entered the item.

On the left is the implementation:

- The left pane shows that 5 requirements became quite a lot of tangled code - hard to read
- So, GenAI-Logic trains AI to generate rules, not code, The 5 requirements became 6 rules - readable.

### 5

That was the "happy path". To be more than a demo, we also must address all the other paths.

These are shown at left - fully met by the create rules (actually executed in the running demo).

As noted in the lower level table, this is the promise of rules and the rules engine:

- **all paths**, in the **right order**, with **automatic change propagation**
- The take-away - you can **trust the rules**

That a big step forward. The hello callout notes that AI-alone missed a few.

On the right, we further ask: trusting rules is great, but how can we trust the AI wrote the *right* rules?
We want AI to fill in the gaps, but we need to know what it did…

We've taught AI how the system works, so it can serve as your **guide** and answer such questions.
In this case, it will answer: I will record the guesses in a report, and highlight the ones you should investigate.
Active human-in-the-loop.

### 6

Code generators classically fail for maintenance: a sea of code you didn't write - and now you have to read it,
understand it, and update it – at low level generated code.

GenAI-Logic has trained AI to:

- Preserve the rules in your project
- Allow you to alter them
- Rebuild the affected rules, leaving all the others in tact.

### 7

Here we see how work moves through the system:

- Person–to-person - see the Process Diagram, upper right
- System-to-System - a Kafka message sent to shipping

All from same originating requirements

### 8

We we've seen how AI creates rules you can read, trust (no-bypass), and maintain.

The the running system - what about the evidence?

- The generates tests for all of the scenarios, inferred from the rules
- Runs the tests as a test suite
- Creates a report that documents what the system actually does:
    - The requirements, traced to the resultant rules
    - The tests, as proof that the rules meet the requirements

---

## Claude's draft

### 1. Prompt

This is one page of requirements, in an AI agent. From it, AI builds an enterprise system: API, logic, security,
integration. Building it is the easy part. The question is governance: can you read what AI built, trust it, and
maintain it?

### 2. The page

The page asks for three kinds of logic: transactions, a process, and a message to another system. Nothing about screens
or code. It runs on your database and your stack: Postgres, SQL Server, Oracle; and Kafka.

### 3. The running app

This app was built from that page. We're adding an item to an order. Behind it, logic prices the order and checks the
customer's credit. That logic is where systems usually go wrong, so let's look at it.

### 4. Rules, not code

On the left, AI alone wrote about two hundred lines of tangled code. On the right, the same five requirements, as five
rules. One line each, readable by the people who wrote the requirements. AI added a sixth to close a gap, and labeled it.

### 5. Trust

Entering an item is the easy path. The rules also run on every other path: changing a quantity, switching a product,
moving the order to another customer. The engine guarantees it, in the right order. AI alone missed two of these. And
where AI guessed, it lists its guesses for you to check.

### 6. Maintain

A month later, the business changes. You change one sentence. AI adds the column, changes only the affected rules, and
reruns all 62 tests. Then it asks what only the business knows. You maintain requirements, not generated code.

### 7. Process and integration

The same page drives the process. Approvals go to the right people, with a deadline and escalation. When the order
ships, a message goes to the shipping company. Logins, work queues and messaging: an enterprise system, not a demo.

### 8. Evidence

And the proof. AI wrote tests from the rules and ran them: twelve of twelve passed for this requirement. A program, not
AI, builds the report: each requirement, its rules, and the tests that prove it. Read it. Trust it. Maintain it.

---

## Notes for the edit

- Video fixes seen in the first cut: slide 5 opens nearly blank for 8 seconds (show the screenshot from the start,
  animate only the callouts); slide 8 needs a few seconds of hold after its last callout; the first frame is blank white.
- Dec 30 2026: Okta removed from the script (slide 2). It works in one of our projects, but is not in the product.
- Slide fixes still open: "Sql/Server" (slide 2), "6 Rules" callout vs the screen's "five rules" (slide 4), the yellow
  callout covering "Missed: old price kept" (slide 5).
