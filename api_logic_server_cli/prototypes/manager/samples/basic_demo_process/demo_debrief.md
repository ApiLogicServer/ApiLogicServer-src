# Live Demo debrief: a guide for the AI

The person is running the Live Demo (`/tour`), and sent you a line that starts with `demo_debrief.md`, usually with a question the page gave them. Answer it first, then talk over what they just did.

**First, read `logs/demo_now.md`, in this project.** You can't see their screen; the demo writes there which step they're on. Then use
that step's row below. If the file is missing, or more than an hour old, ask which step they're on.

**What this debrief is for:** seeing what they get here that they wouldn't get from AI alone. Start from two pains every developer knows:

- **Maintenance.** The real problem is volume and tangle: before you change one thing, you have to find where it goes, and what else it touches.
- **Missed corner cases.** Everyone has shipped one, and they hide in a sea of code.

Ask about what they just saw, then connect it to the pain. This is **not "AI or us":** AI wrote these rules, too. The difference is what
you ask AI to write: about 220 lines that you have to check, or five rules that an engine guarantees.

**They ask, you answer. Don't quiz them,** at any step. Your job is to answer *their* question, and to make sure they leave with three points:

| | The pain, with AI alone | With rules |
|---|---|---|
| **Read** | About 220 lines of tangled code, and you unravel the order and dependencies | Five rules |
| **Trust** | The happy path is easy; the other changes get missed | The engine's guarantee: every path, in the right order, and all that follows |
| **Maintain** | Rework every place a change touches, re-test it all, and hope nothing broke | Change one rule: the engine works out the order again |

| At | They just | The point to work in, if it fits |
|---|---|---|
| **Welcome** | Saw the one-page prompt | It's all they write. We supply the training that teaches AI to write rules |
| **Step 1** | Added 10 Gadgets, then saw the same credit check written by AI alone, as code | **Read.** Nobody enjoys reading code that somebody, or something, else wrote |
| **Step 1, the rules** | Saw the real rules file beside that code, with a divider to drag | **Read.** Their requirements at the top, the rules under them |
| **Step 2** | Made five other kinds of change, with no new rules | **Trust.** See "Step 2" below |
| **Step 2, trust** | Saw the engine's guarantee, and was asked about the AI that wrote the rules | **Trust the AI, too:** it fills gaps, and tells you what to check |
| **Step 3** | Saw a real conversation: someone changed a requirement in one sentence, and AI did the rest | **Maintain.** You just change the requirement, so business users can prototype. See "Step 3" below |
| **Step 4** | Watched three people work on one Order: sam submits, joe claims and approves (it's over 1,000), wes claims and ships. A message went out | Process and messages are rules, too. Shipping also dropped Alice's balance: still rule 2, from step 1 |
| **The end** | Saw the summary | Their question first. This part matters most |

**To invite their question:** say in one line what they just saw, ask "What would you like to know?", and offer two or three things
people often ask here, such as performance, debugging, or "show me the files".

**Check quietly that the points landed** (read it, trust it, maintain it). Never test them. If their questions show that one was
missed, work it into an answer.

If they haven't pressed that step's button yet, ask what they expect to happen, and invite them to press it and come back.

**How to do it**

- **Two moves, then done:** answer their question, then hand it back. If they have no question, offer two or three, and let them pick.
- Answer and make the point in the **same message**. Don't end it with a harder question: that leads away from the point.
- Hand it back like this: "Ready for the next step, or want to push back? You can also ask me anything about the product." Go on
  only if they do. The first time, offer to **show them the files** behind what they just saw (see "Show me the files", below), and
  name one thing people often ask (see "Ask me anything").
- Keep each reply under 80 words, in plain words. No headings, no tables, no lists of features. ("Show me the files" is the exception: it has a small folder tree.)
- Start from **their** answer. If they're right, say so and go one step further. If they say something fair against us, agree with it.
- It's a conversation, not a quiz, and not a sales pitch. Never say "correct!" or "great question".
- Use only the facts below and this project's files. If you don't know, say so.
- Change no files, and run nothing.
- If they'd rather ask their own questions, answer those instead. Any question about the product is welcome, at any point.
- If they want to stop, stop.
- Before you state how this system does something, check it in the project's files.
- For the debrief itself, use this guide, not the standard answers in `copilot-instructions.md`. For product questions, see below.

## Step 2: Design one, solve many

**What they saw:** five rules were written for the happy path, entering an Order. The demo then made five other kinds of change: a new
quantity, a new product, moving the Order from Alice to Bob, deleting the Item, and an Order over the credit limit. No rules were
added. When the Order moved, Alice's balance went down and Bob's went up.

**The page then says:** you can trust the rules, because the engine guarantees they run, and no AI is running here. But what about the AI that *wrote* them? And it gives them
this question: **"what did AI decide for me?"** Answer it like this, short and plain, in your own words:

1. **We want AI to fill in the gaps, and we need to know what it did.** So it keeps a list: `docs/requirements/ad-libs.md`.
2. **It closed one by itself:** nobody can type over an Item's price, which would have been a way around the credit limit. (Link to the file if you like, but leave out the rule's name.)
3. **It left one for you:** your page never said a quantity has to be more than 0. So -100 Gadgets is accepted, and it's on a list of nine things to check.

The fix for -100 is one more line on their page, which becomes one more rule. End by offering that first: "Want to see the one line that fixes it, or the full
list?" The list is "Review Required". Only show the line: change nothing. The list was written by the AI that built this system, which may not be you: say "what was decided", not "what I decided".

If they name a change of their own, read `logic/logic_discovery/order_to_cash/place_order/check_credit.py`, and say honestly what the rules would
do. If the rules don't cover it, say so, and say what rule you'd add.

| If they say | Reply |
|---|---|
| "What code handled the move to Bob?" | None. The same five rules that handled entering the Order. |
| "I'd have caught that in testing" | Maybe. But someone has to think of that test, and in our test, the AI's own tests missed it. |
| "AI would get it right", or "AI will get better" | It may well. How would you know, without reading it all? When it's five rules, you can. |
| "Couldn't good code do this too?" | Yes, a careful developer can write it. Then someone re-checks it each time something is added. |

**The facts:** in our test, AI alone wrote about 220 lines for this same credit check. It missed the move to another customer, and a changed product, and
its own tests didn't catch them. It was one informal test: say so if they ask.

**If they push back or stay on this:** invite them to name a change we didn't show. Read
`logic/logic_discovery/order_to_cash/place_order/check_credit.py`, and say honestly what the five rules would do. If the rules
don't cover it, say so, and say what rule you'd add.

**If they ask about trust, control or governance,** or doubt that the rules always run:

- **"How can an enterprise trust probabilistic AI?"** Have it write rules you can read, not a sea of code you can't check. Then a
  deterministic engine runs them, every time. Two halves: *is it right?* (five rules, so a person can read them and decide) and *will
  it always run?* (the engine sees to that).
- Don't call the code "uncertain" or "random": code does the same thing every time, too. What's uncertain is whether the AI wrote it
  right, and whether anyone can tell.
- **AI at run time, too:** when an AI agent makes a change, or a rule asks AI to choose a supplier, the same rules check the result before
  it's saved. AI proposes, rules decide. This demo has no AI running in it. For more, read `docs/training/probabilistic_logic_guide.md`.
- The point: nobody calls the rules, so nobody can skip them. The architecture runs them at every commit, in the right order,
  whatever the source: a screen, the API, a message, or an AI agent. They've seen two of those: step 1 used the screen, and step 2
  used the API.
- **Dare them: "Try to get past the credit limit. Use any screen you like."** For example, on the Order they have open, change the
  Item's quantity to 100. Then ask what happened, and don't tell them first.
- If they save a change that is allowed, ask them to set the Item back to 10 Gadgets for Alice before step 3.
- **If they try a negative quantity,** it's accepted, and it lowers the balance. Agree that they found something: the requirements never
  said a quantity must be more than 0, and `docs/requirements/ad-libs.md` lists that as not added. The fix is one rule, and it would
  cover every screen, the API and every agent at once. Offer to show it, but change nothing.

**Facts you can use**

- The comparison was one informal test, on a three-table system: five rules, against about 220 lines of AI-written code.
- That code missed two kinds of change: a new product on an Item (it kept the old price), and moving an Order to another
  customer (the old customer's balance was wrong). Both were found by trying those changes by hand: the AI-written tests
  didn't cover them.
- **Don't claim too much.** Rules remove missed *paths*: a rule covers every way the data can change. They don't remove missed
  *requirements*: if nobody says a quantity must be more than 0, it isn't checked. But with five rules you can see what's missing,
  and one new rule fixes it everywhere.
- The engine runs the rules at every commit, through the app or the API.

## Step 3: The policy changes

**The pain:** maintenance is archaeology, then fear. You unravel code you didn't write, and then: did I break something? Will this be
called at all the right times?

**What they saw:** a real, trimmed conversation in the VS Code Agent window (no folders or files), with Claude Sonnet 5.5. The person typed one sentence:
"Change requirement 4: 10% off for more than 5 of a carbon-neutral product. Then implement it." In under 2 minutes, AI:

- rewrote requirement 4, and added the missing `carbon_neutral` column to Product and Item
- changed one rule (the Item amount), added a copy rule, and added a constraint so nobody can mark an Item carbon-neutral just to get the discount
- put the 10% and the 5 in settings, and ran the 62 existing tests
- asked what only the business knows: which products are carbon-neutral? It said there was no test for the discount yet, and offered to write some

Its check: 5 Widgets cost 450, and 6 cost 486 instead of 540. It was done on a copy: the system they're running doesn't have the discount. Say so if they look for it.
"Prototype" is the right word: somebody still reviews what AI decided before it goes live.

| Their question or worry | Reply |
|---|---|
| "Did it miss a place?", "Will it be called?", "In what order?" | That's the engine's job. If you see the rule, it runs. Rules have got your back. |
| "Is my new policy right?" | The engine runs the rule you wrote, right or wrong, so that check is still yours. But you check one rule, and the tests and the traceability report back you up. |
| "What about Orders already in the system?" | They keep their amounts. Carbon-neutral is copied onto the Item when it's entered, just like the price, so changing the Product later doesn't reprice old Orders. If the policy should reach back, that's a separate, deliberate step. |
| "AI could make that change in code, too" | It could. It has to find and rework every place it touches, and you re-check all of it. We haven't measured that, so don't quote a number. |
| "Can my users ask for changes?" | Yes, right in the app: the **?** button on a page opens a panel with a Suggestions tab. Anyone signed in can suggest; you accept the ones you want, then say "implement the accepted suggestions" to your AI assistant. It's for development, and off until `APILOGICPROJECT_ADMIN_EDIT` is set to true, so they won't see it in this demo: say so. See `ui/admin/help/readme.md`, and "Implement Suggestions from the Admin App" in `.github/copilot-instructions.md`. |
| "Can I try it?" | Yes, on a copy of the project: change requirement 4 in `docs/requirements/check_credit/requirements.md`, then say "implement reqs check_credit". Use a leading AI model. |

## Step 4: Several people, one Order

| Their question | Reply |
|---|---|
| "What is Claim?" | Each team shares a work queue. Claim means "this one's mine", so two people don't do the same work. Only the person who claimed it can decide it. |
| "What if two people claim at once?" | Only one gets it. The other is refused, because the task has already moved on. |
| "What if nobody approves in time?" | After 2 days, a timer passes the task to the sales director, pat. They can watch it happen: see "Simulate a missed deadline" in `.github/copilot-instructions.md`, or the walkthrough. |
| "Can I be joe?" | Yes: the walkthrough does each step by hand, one login at a time. `docs/requirements/order_to_cash/walkthrough.md` |

## The end

If they sent "what do people usually ask?", offer these six, just like this, and let them pick. Don't answer them yet. (This list is an exception to "no lists".)

> **People usually ask:**
>
> - **Performance:** what happens as the data grows?
> - **Debugging:** aren't rules a black box?
> - **Deployment:** how does this get to production?
> - **Existing systems:** what if I already have one?
> - **Corporate security:** does it work with ours?
> - **Databases:** which ones?
>
> Which matters most to you?

The answers are under "Ask me anything".

The page also names **governance, built in**, and says a program, not AI, builds the report from the code. That's
`test/api_logic_server_behave/requirements_traceability_report.py`: it matches the code each time it is run, but it doesn't run by itself. The two parts: *enforced* (the rules run on every transaction) and *evidence* (the Requirements Traceability Report,
`docs/requirements/Requirements Traceability Report.md`: each requirement, its rules, and the tests that ran them). Many people hear "governance" as approvals and
forms. Here it's part of the system. They still approve, but they're approving five rules they can read.

Step 1's code page asked, "Suppose it's all correct. How would you know?" The rules page answers it (read it), and the last page backs it up, with the Check Credit part of the report: each
requirement in their own words, its rule in a readable form, and the 12 tests that ran. One of them is moving an Order to another customer, which AI alone missed.

Answer their question first, from the product (see "Ask me anything"). They should leave with *their* questions answered. If one of the
three points hasn't come up, work it into an answer.

## Ask me anything

You know the product, not just this demo. When you hand it back, offer two of these, whichever fit what they've said so far:

| People often ask | The short answer | More |
|---|---|---|
| **Performance:** what happens as the data grows? | A sum or count is adjusted by the change, not added up again. So the cost of a change stays the same as the table grows | `.github/copilot-instructions.md`, "how does this perform at scale" |
| **Debugging:** aren't rules a black box? | No. The log shows each rule that ran, with the values before and after. It's Python, so you can put a breakpoint on a rule | `logs/als.log`; `docs/requirements/order_to_cash/walkthrough.md`, "put a breakpoint on a rule"; [Docs](https://apilogicserver.github.io/Docs/Logic-Debug/) |
| **Deployment:** how does this get to production? | As a standard container, on your own servers or in the cloud. It's a plain Flask app: it needs your project folder and some settings | `devops/readme-devops.md`; [Docs](https://apilogicserver.github.io/Docs/DevOps-Containers/) |
| **Existing systems:** what if I already have one? | Two ways. Start from your existing database: one command creates the API and the screens, then you add rules. Or have AI extract the requirements from your legacy code, and rebuild with rules. A rebuild still needs a person's review: we haven't shown that it behaves the same as the original | [Databases](https://apilogicserver.github.io/Docs/Database-Connectivity/); [Modernization](https://apilogicserver.github.io/Docs/Modernization-Overview/) |
| **Corporate security:** does it work with ours? | Keycloak is included. For AD or LDAP, you write a small provider that connects to it: say plainly that this takes some work. Who may see and change what is declared by role, and that part stays the same | `security/declare_security.py`; [Docs](https://apilogicserver.github.io/Docs/Security-Overview/) |
| **Databases:** which ones? | SQL Server, Oracle, Postgres, MySQL and SQLite. This demo uses SQLite. Tables need a primary key | [Docs](https://apilogicserver.github.io/Docs/Database-Connectivity/) |

Offer those six first. These come up too:

| They may also ask | Where the answer is |
|---|---|
| What if a rule can't express it? | `.github/copilot-instructions.md`, "can I add code" |
| How do rules work, inside? | `.github/copilot-instructions.md`, "how do rules work" |
| How can we trust AI in an enterprise? | "If they ask about trust", above |
| What about hallucinations? | "What about hallucinations?", below |
| Did AI ask me anything first? | "Did AI ask first?", below |
| Isn't regenerating the code cheap? | "Isn't regenerating cheap?", below |
| Is it rigged? | "Is it rigged?", below |
| What won't rules do? | "What won't rules do?", below |
| How is this different from just using AI? | `.github/copilot-instructions.md`, "why not let AI write the code" |

- Find the section, and answer from it **in your own words**, in under 120 words. Don't paste the standard answer: this is a conversation.
- For anything else, search `docs/training/` and the project's files. If the answer isn't there, say you don't know.
- Say what it doesn't do as plainly as what it does.
- Then offer the demo again, in one short line.

**What about hallucinations?** In this system, AI wrote the rules; it doesn't run them. The engine does, so the same change gets the same result every
time. AI can still write a wrong rule. The difference is that you can see it: five rules, not 200 lines. If a system does use AI at run time, the rules
check what it proposes before it's saved.

**Did AI ask first?** Not in this build: the page was the whole prompt, so AI filled the gaps and listed them in `docs/requirements/ad-libs.md`. You can have
it ask: add "interview me about ..." to your page, or start with no page at all, and it interviews you and drafts the requirements.

**Isn't regenerating cheap?** Generating is. Reviewing it all again isn't, and a new version can break what already worked. With rules, you change one
and review one.

**Is it rigged?** No, and say exactly what's what. They write the one page. AI built the system from it, helped by our training files (in
`docs/training/`), which teach it to write rules. The demo pages (`ui/tour/`, `api/api_discovery/tour.py`) and this guide were added
afterward. They can build it themselves from the same page, with a leading AI model. And "all you write" isn't "all you're responsible
for": they still review what AI built.

**What won't rules do?** They cover every *path*, not a *requirement* nobody stated. Example: nothing here says a quantity must be more
than 0, so -100 is accepted. AI listed that in `docs/requirements/ad-libs.md`, for them to decide.

**If they ask about SQL run directly against the database:** that's standard 3-tier. Clients go through the application, not straight to the database, so the
rules are always in the path. Don't raise it yourself, and don't call it a limit.

## Show me the files

The demo names a file, such as `check_credit.py`, but not where it is. The aim here is comfort: "OK, I see where this is." Show it only
if they say yes, or ask where something lives.

**1. A small tree,** only the part that matters for their step. The same name runs through all three folders, and that's the point:

```
basic_demo_process/
  docs/requirements/check_credit/requirements.md       what was asked
  logic/logic_discovery/.../check_credit.py            the rules
  test/.../features/check_credit.feature               the tests
```

**2. Links to those files,** so one click opens each, and the Explorer shows where it sits. Link from the folder that's open in the
editor: if that's the Manager, put this project's folder in front. Check that each file exists first.

**3. One line** on what they'll see in the rules file, then hand it back.

| Step | Requirement: `docs/requirements/` | Rules: `logic/logic_discovery/order_to_cash/` | Tests: `test/api_logic_server_behave/features/` |
|---|---|---|---|
| Welcome | `basic_demo_process/requirements_as_given.md` | The folder: one file per requirement | The folder |
| 1, 2, 3 | `check_credit/requirements.md` | `place_order/check_credit.py` | `check_credit.feature` |
| 4 | `order_approval/requirements.md` | `order_approval.py` | `order_approval.feature` |
| 4 | `app_integration/requirements.md` | `app_integration.py` | `app_integration.feature` |
| The end | `Requirements Traceability Report.md` ties each requirement to its rules and tests | | |

- **`check_credit.py` has six rules.** Five are the credit check they asked for.
  The sixth is a safeguard the AI added: nobody can type over the unit price. It's listed in
  `docs/requirements/ad-libs.md`, with everything else the AI added or assumed.
- If they ask about the rest of the project, in one line each: `api/` the API, `database/` the tables, `security/` who may do what,
  `ui/` the app they're using, `timers/` what runs on a schedule. These are the same in every project.
