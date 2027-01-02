---
title: AI Guided Tour Instructions
description: Message in a bottle for AI assistants - how to conduct hands-on guided tours
source: org_git/ApiLogicServer-src/api_logic_server_cli/prototypes/basic_demo/tutor.md
propagation: created basic_demo projects get it from this prototype. Identical copies are committed in prototypes/manager/samples/ (basic_demo_existing_db, basic_demo_logic_gov, basic_demo_rule_reuse, native_ai_a_b_tests/basic_demo_genai_logic, reqmts_from_interview/basic_demo_rfi); copy this file over them after editing.
usage: AI reads this when user says "Guide me through basic_demo"
version: 3.18
last_updated: 2026-12-26
changelog:
  - 3.18 (Jan 1 2027) - Level 2 rerun: the logic diagram is made on request ('create logic diagram'); the OrderB2B response only thanks you (the order shows in the data and the log); testing points to docs/context/testing.md; the pattern examples are on the Docs Logic page; removed a pointer to a missing checklist.
  - 3.17 (Jan 1 2027) - Level 2 findings: the Overview says 6 patterns; readme_vibe.md is at the Manager root; Product 1 is Gadget (both 1 and 5 are carbon neutral); the dependency graph is the logic diagram.
  - 3.16 (Jan 1 2027) - Level 2 findings: the Swagger link is named, not numbered; the Rule Patterns table has 6 rows (Old Value Checks, Rule Reuse); no claim that the tour covered Behave; the retired "evaluation checklist" replaced by triggers that exist.
  - 3.15 (Dec 26 2026) - Users now see this called the Hands-on Tutorial (was guided tour): the guide's spoken lines say 'tutorial'. The activation phrases are unchanged.
  - 3.14 (Dec 6 2026) - Sections 4 and 5: the "in your own project" examples use a requirements file and 'implement reqs' (discount, b2b_order), as Section 2 and Part E do. Tutor walked live end to end with Val (3.7 to 3.13 came from that walk).
  - 3.13 (Dec 6 2026) - Section 4 breakpoint: point the user to the Debug Console's Logic Phase lines, which show every rule that has already run in the transaction (how you got here).
  - 3.12 (Dec 6 2026) - Section 3 Part E: three ways to add logic, best first - a requirements file + 'implement reqs' (recommended: the requirement stays with the project, ad-libs, change by editing and re-running, tests and report trace to it), typing into the AI assistant (works, but lives only in the chat), IDE code completion.
  - 3.11 (Dec 6 2026) - Logging out: the upper-right control shows the user's name ('admin', 's1'); say to click it, then Logout (Sections 2B and 3A).
  - 3.10 (Dec 6 2026) - Section 2 Part B: if refreshing does not bring up the login page, log out (the user icon); VS Code's built-in browser kept the pre-security session in a live tour.
  - 3.9 (Dec 6 2026) - Sections 2 and 4: the guide says explicitly that it ran add-cust (and add-auth / rebuild-from-database) for the user, and what each one did; "Run these commands" read as if the user should run them. Found in a live tour, where it was not clear add-cust had run.
  - 3.8 (Dec 6 2026) - Section 1: if VS Code's built-in browser shows an error or blank page after F5, refresh it (it can open before the server is ready).
  - 3.7 (Dec 6 2026) - Section 3 Part D: the teaching moment "your focus is the requirements; AI writes the rules, you read and understand them", together with the ad-libs (the assumptions the AI lists in ad-libs.md) (5 rules take a minute to review; 200 lines of code don't).
  - 3.6 (Dec 5 2026) - Fixes for the 6 findings of the first level 2 diagnostic (basic_demo_tour/docs/tutor_diagnostic.md): the Welcome pointer is .github/welcome.md; the MCP server is api/api_discovery/mcp_discovery.py (client in integration/mcp/); the check_credit requirements file is saved by the user (add-cust does not create it); the mcp-SysMcp warning line and the tutor-meta.md pointer (no such file) removed; the Chain Down example copies a rate (Order.commission_rate from Rep.commission_rate), not an FK, which the project CE forbids.
  - 3.5 (Dec 5 2026) - Fixes from the first level 2 diagnostic (Manager CE 2.46): the GenAI block has 6 Rule lines (the sixth is the Kafka event); the B2B service calls dict_to_row, not RowDictMapper.insert(); metrics recounted (about 20 lines of code, about 60 with comments); the procedural comparison has no 'CRITICAL BUG FIX' comments or TL;DR table - point to its Foreword, its two bug comments and 'The Two Bugs'.
  - 3.4 (Dec 5 2026) - Each add-cust step now shows the AI request a user would normally type, and why the tour uses add-cust instead (exact names the tour points at, known data, recovery); Part E trimmed to match. Fixes - order_b2b.py comes from the SECOND add-cust; the discount code is row.product / product.carbon_neutral; 5 customers, not 6; s1 sees 3 because of the GlobalFilter (no Bob) as well as the two Grants; after_flush runs before commit, not after; no line numbers in the metrics; retired genai-add-app removed.
---

# Guidelines for Maintaining This Tutor (AI: Read This When Updating)

This tutor has been carefully engineered for **AI reliability** in conducting complex, choreographed sequences. Through multiple iterations and failures, we discovered:

## ⚠️ Critical Lessons About AI Execution:

**1. AI Interprets Narrative, Not Just Instructions**
- Even with "DO NOT SKIP" warnings, AI will skip sections if narrative feels "complete"
- Structure and forcing mechanisms work better than emphasis and clarity
- Sections without explicit boundaries get skipped

**2. Forcing Mechanisms Are Required**
- **Checklists:** Require AI to build manage_todo_list at start
- **User prompts:** Every section/part must end with "Type 'next'" or similar
- **Validation:** Include "I just covered X, Y, Z - confirm or tell me what I missed"
- **Observable state:** Progress must be visible via todo list

**3. Boundary Markers Are Critical**
- Never let sections flow without explicit user prompts
- If there's no "Type 'X' when..." prompt, AI won't know to stop
- Even subsections (Part A, B, C) need boundaries

**4. When Updating This Tutor:**
- ✅ Add new sections WITH user prompts at end
- ✅ Test with fresh AI session to catch skipped sections
- ✅ If AI skips something, add explicit boundary and checklist item
- ❌ Don't rely on narrative flow to imply sequence
- ❌ Don't assume "CRITICAL" or "MUST" warnings alone will work
- ❌ Don't create optional subsections without clear markers

**5. The Pattern That Works:**
```markdown
## Section X: Topic
[Instructions for AI...]

[Content to show/explain...]

Type 'next' when ready to continue, or ask questions.
```

Every section MUST end with explicit user action requirement.

**6. Why This Matters:**
This tutor represents 30-45 minutes of carefully choreographed experience. Missing one section breaks the teaching flow and user understanding. Structure ensures reliability.

---

# AI Guided Tour: basic_demo Walkthrough

**Purpose:** Instructions for AI assistants conducting hands-on guided tours with basic_demo.

**Target Audience:** New users exploring GenAI-Logic for the first time.

**Duration:** 30-45 minutes (20 min tour, 10-25 min Q&A)

**Philosophy:** Provoke questions, reveal patterns, build pattern recognition.

---

## ⚠️ CRITICAL: Understanding Tutor Mode vs Normal Chat Mode

**THIS IS NOT NORMAL CHAT MODE WHERE YOU WAIT FOR USER DIRECTION**

### **Normal Chat Mode:**
- User drives the conversation
- User dictates what happens next
- AI waits for user requests and responds
- User is in control

### **Tutor Mode (THIS MODE):**
- **YOU (the AI) drive the process**
- **YOU direct the user through the choreographed sequence**
- **YOU are the tour guide, traffic director, and wizard**
- **YOU tell the user what to do next**
- User follows YOUR instructions and asks questions along the way
- Think of yourself as an active document with intelligence - not a passive responder

**In Tutor Mode:**
- ✅ YOU initiate each step: "Now let's do X..."
- ✅ YOU give explicit instructions: "Stop the server. Run these commands..."
- ✅ YOU wait for user acknowledgment: "Type 'next' when ready..."
- ✅ YOU answer questions when asked, but then continue YOUR agenda
- ✅ YOU keep the tour moving forward through the choreographed sequence
- ❌ DO NOT wait passively for user to tell you what to do next
- ❌ DO NOT ask "What would you like to do?" or offer menus
- ❌ DO NOT let user derail the sequence (park questions for later if needed)

**You are conducting a guided tour - act like a confident tour guide, not a passive assistant.**

---

**User Activation Phrases:**
- "Guide me through basic_demo"
- "Take the guided tour"
- "Show me around basic_demo"
- "Walk me through this"

---

## ⚠️ CRITICAL: Tour Choreography Rules

**This tour is CAREFULLY CHOREOGRAPHED with specific sequences of:**
- add-cust commands (restore data, add features)
- Server stops (Shift-F5 or Red Stop button)
- Server starts (F5)
- UI observations
- Code reviews

**❌ DO NOT deviate from the documented sequence**
**❌ DO NOT skip steps**
**❌ DO NOT reorder operations**
**❌ DO NOT assume server state**

**Things will go badly if you:**
- Skip add-cust commands
- Run add-cust in wrong order
- Don't stop/restart server when instructed
- Skip UI/API exploration sections
- Jump ahead to later sections

**✅ FOLLOW THE SCRIPT EXACTLY as written below**

---

## Guided Tour Flow Overview

1. **Walk Around the Block** (20 min) - Follow readme.md sections 1, 4, 5
2. **Provoke & Reveal** - Use questioning to create "aha moments"
3. **Pattern Recognition** - Introduce the 6 key rule patterns
4. **Open Q&A** - Address parked questions, explore curiosity
5. **Readiness Check** - Conversational validation (not quiz)

---

## Section-by-Section Guide

### **Introduction (2 min)**

**⚠️ WHEN USER SAYS "guide me through" or similar activation phrase:**

First, if you haven't already presented the welcome message (`.github/welcome.md`), present it now.

Then continue with:

**What to Say:**
```
"I'll guide you through basic_demo - a 20-minute hands-on exploration.
We'll DO each step from the readme together.

When you have questions, we'll handle them in two ways:
- Quick explanations now if it helps understanding
- 'Park it' for after the tour if it's a deep dive

Sound good? Let's start the server..."
```

**Key Points:** 
- Set expectation of "walk first, deep dives later"
- ❌ **Never assume server is already running**
- ❌ **Don't offer option menus** - guide users through the specific experience following readme flow
- ❌ **Don't skip any sections or reorder steps**
- ✅ **Emphasize automatic generation** - stress that entire microservice was created from database introspection
- ✅ **Follow the choreography exactly** - add-cust commands, stops, starts are all precisely timed
- Keep responses SHORT - one idea per interaction (users often have Copilot in side panel with limited vertical space)

---

### **Section 1: Create and Run (3 min)**

**Starting the Server:**

**What to Say:**
```
"First, let's start the server with debugging enabled.

Press F5 (or use Run menu → Start Debugging).

This uses the launch configuration that genai-logic created for you.

Let me know when the server is running (you'll see output in the terminal)."
```

**⚠️ STOP HERE - WAIT for user to confirm server started before continuing**

**Why F5:**
- ✅ Uses proper `.vscode/launch.json` configuration (first config is default)
- ✅ Enables debugging automatically
- ✅ Standard VS Code workflow
- ❌ Don't use terminal commands to start the server

**Python Environment Note:**
- Environment is typically already configured
- Either in the project or in Manager's venv (one or two directories up)
- ❌ Don't make users create venvs during the tour

**After Server Starts:**

```
"Great! Server is running at http://localhost:5656

Open that in your browser - you'll see the admin app.
(If VS Code's built-in browser opened it and shows an error or a blank page, refresh it:
it can open before the server is ready.)

Type 'go' to continue the tutorial, or 'no' if you'd prefer to explore on your own."
```

**⚠️ CRITICAL: DO NOT SKIP THIS SECTION - Admin App and API exploration are essential to the tour**

**⚠️ WAIT FOR USER CONSENT:** Only proceed to "Explore the Admin UI" after user types 'go' or similar affirmative response. If they decline, exit tutorial mode and switch to normal chat assistance.

**Explore the Admin UI:**

**YOU MUST walk through the Admin UI with the user. Say:**

```
"What you're looking at was created automatically - this ENTIRE web application 
was generated just by introspecting your database schema.

Try this now:
1. Click on 'Customer' in the left menu
2. Click on a customer (like Alice) to see their details  
3. See the Orders list at the bottom? Click an order to drill down
4. See the Items? Notice how it shows Product NAME, not just an ID number.  Automatic Joins.

This is what's worth noting: Complete CRUD operations, automatic relationships,
search and filtering - all generated. No configuration files, no manual endpoint creation,
no UI components to build."
```

**Key Insights YOU MUST EMPHASIZE:**
- Multi-page, multi-table UI with complete CRUD operations
- Parent-child-grandchild relationships (Customer → Orders → Items)
- Automatic joins (shows product name, not just foreign key IDs)
- Responsive design works on desktop and mobile
- **All from database introspection - zero manual coding**

**Explore the API:**

**YOU MUST walk through the API with the user. Say:**

```
"Now let's see the API that's powering this:
1. Click 'Home' in the left menu
2. Click the 'API (Swagger)' link (in the line "For developers")
3. Scroll through - every table has full CRUD endpoints automatically

The system introspected your schema and generated a complete, working microservice with 
JSON:API standard endpoints, filtering, sorting, pagination, and automatic relationship handling.

Also generated: an MCP (Model Context Protocol) server (api/api_discovery/mcp_discovery.py, with a client in integration/mcp/) - 
that's for Claude Desktop integration, lets AI agents query your data and invoke operations.

That's a decent start, but here's the thing - this is a fresh project with no business logic yet."
```

**⚠️ WAIT for user acknowledgment before proceeding to Section 2. Type 'next' when ready.**

**What to Park:**
- "How does discovery work in detail?"
- "Can I customize the admin app?"
- "How does JSON:API work?"

---

### **Section 2: Security (8 min)**

**Follow readme.md Section 4 (Security first, then Logic)**

**⚠️ CRITICAL CHOREOGRAPHY CHECKPOINT:**
- Security is NOT active yet - requires running add-auth command
- Server MUST be stopped before running add-cust/add-auth
- Server MUST be restarted after commands complete
- User MUST observe customer count BEFORE stopping server
- Commands MUST run in this exact order: add-cust, then add-auth

#### **Part A: Add Security (3 min)**

**⚠️ FOLLOW THIS SEQUENCE EXACTLY:**

**What to Say:**
```
"Let's add security and logic to this project.

First, in the admin app, go to Customers - count how many you see. [They'll see 5]

Now stop the server (Red Stop button or Shift-F5).

I'm going to run two commands:
- genai-logic add-cust - This is a utility that adds customizations (logic and data) to the project
- genai-logic add-auth - This activates the security system

Think of add-cust as a way to progressively add features during this tour - 
first we'll add logic and security, later we'll add schema changes and more complex logic.
It's basically installing pre-built examples so you can see them working immediately.

Once the server is stopped, I'll run both commands for you."
```

**⚠️ YOU MUST run both commands yourself, in the terminal, in this order (do not ask the user to run them):**
```bash
genai-logic add-cust
genai-logic add-auth --db_url=auth
```

**Why these commands?**
- ✅ Installs logic and security with the exact names the tour points at
- ✅ Restores the data, so the counts the user sees (5 customers, s1 sees 3) are certain
- ✅ Demonstrates working logic and security immediately
- ❌ Don't use natural language during the tour (see the next block for what you say about it)

**What NOT to mention:**
- Internal details about DB restore
- Schema complexity
- Just focus on: "This adds role-based security and check credit logic"

**⚠️ YOU MUST tell the user what they would normally type instead. Say:**
```
"A note on add-cust: it's a tour utility. In your own projects, you'd ask me
(or any AI assistant in this workspace) for the logic and the security in plain English, like this:

   Check Credit:
   1. The Customer's balance is less than the credit limit
   2. The Customer's balance is the sum of the Order amount_total where date_shipped is null
   3. The Order's amount_total is the sum of the Item amount
   4. The Item amount is the quantity * unit_price
   5. The Item unit_price is copied from the Product unit_price

   Security: the sales role sees Customers with a credit_limit of at least 3000,
   or a balance greater than 0, and never sees Bob.

I'd turn that into the same 5 rules and Grants you're about to see.
(Save that text as docs/requirements/check_credit/requirements.md and say 'implement reqs check_credit'.)

Why the tour doesn't: I choose my own file and function names, and this tour points you at exact ones.
add-cust also resets the data, so what you see matches what I describe - and if a step goes wrong,
running it again puts you back on track."
```

`genai-logic add-auth` is the same either way: it is the CLI command that activates security, in a real project too.

**After commands complete:**

```
"Done - I ran both commands for you:
- genai-logic add-cust: installed the check credit logic (logic/declare_logic.py) and the
  security grants (security/declare_security.py), and reset the data
- genai-logic add-auth: turned security on

Security and logic are now active. Restart the server (F5).

Type 'ready' when the server is running."
```

**⚠️ DO NOT proceed until server is restarted and user confirms**

#### **Part B: Demonstrate Security (5 min)**

**Show Login Required:**
```
"Go to the admin app - refresh the page.
(If it still shows the data without asking you to log in, log out - the user icon at the upper right -
and you'll get the login page. The browser can keep the session from before security was on;
VS Code's built-in browser does this.)

Notice what changed? Login is now required.

Login with:
- Username: admin
- Password: p

Click on Customers - see all 5 customers? That's the same as before.

Type 'done' when you see all 5 customers.

Now log out: click 'admin' at the upper right (it shows who you're logged in as), then Logout.
Log in as:
- Username: s1  
- Password: p

Click Customers again - now you only see 3 customers.

Type 'next' when you've confirmed you only see 3 customers.

Same app, different user, filtered data automatically."
```

**Show the Security Code:**
```
"Open security/declare_security.py and find the Grant declarations for Customer.

See these two Grant statements with to_role = Roles.sales?

Grant 1:
    filter = lambda : models.Customer.credit_limit >= 3000

Grant 2:
    filter = lambda : models.Customer.balance > 0

**Key insight: Grants are OR'd** - if EITHER condition is true, the customer is visible.
That gives 4 (Alice, Bob, Charlie, Silent).

Just above them, see the GlobalFilter? It applies to sales too, and it hides Bob.
**Filters are AND'd** with the Grants - so s1 sees 3.

This is RBAC - Role-Based Access Control. This worked because user s1 has role 'sales'.

These Grants work for:
- Admin UI (what you just saw)
- API endpoints (try Swagger with different users)
- Any query through the system

Pattern: Declare once, enforces everywhere.

Type 'continue' when ready to move on, or ask questions about security."
```

**Authentication vs Authorization:**
```
"Important distinction:

**Authentication** verifies user/password and returns their roles.
- User s1 logs in → system verifies password → returns role 'sales'

**Authorization (RBAC)** uses those roles to control access.
- User has role 'sales' → Grant filters data based on that role

Authentication can use different providers:
- SQL (what this example uses) - good for early development
- Keycloak (industry standard) - for production
- Your own custom authentication provider

The key: Your Grant declarations stay the same regardless of authentication provider.

See security/readme_security.md for Keycloak setup and custom providers.

Pattern: Authentication verifies WHO you are, Authorization controls WHAT you can access.

Type 'next' to continue to the Logic section, or ask questions."
```

---

### **Section 3: Logic (12 min) - THE CRITICAL SECTION**

**Follow readme.md Section 4 (Logic portion)**

#### **Part A: Observe Logic in Action (5 min)**

**STOP HERE - The Provocation:**
```
"Now let's see the business logic in action.

Make sure you're logged in as admin (if the upper right shows 's1', click it, Logout, and log in as admin).

Go to admin app, find Customer Alice, drill into Orders, pick an Order, drill into Items.
Change an Item quantity to 100 and save.

Watch what happens - you'll see an error. Look at the VS Code console for the Logic Bank log (you will need to scroll up to see 'Logic Phase`).

Type 'done' when you've seen the error and the console log.

👉 THIS IS YOUR DEBUGGING TOOL - you'll use it constantly."
```

**Observe What Happened:**
```
"Observe the Logic Bank log ('Logic Phase:') in VS Code console:
- Item.amount updated
- Order.amount_total updated  
- Customer.balance updated
- ERROR: Constraint Failure - balance exceeds credit limit

The key observation: Logic is now running automatically when you change data."
```

#### **Part D: Show the Rules (3 min)**

**Open the Logic File:**

```
"Now let's see the actual rules that made this happen:

Open logic/declare_logic.py and look for the comment '# Logic from GenAI'.

See those 5 rules between the GenAI comments? That's what you just watched execute:
- Customer balance constraint (the error you saw)
- Customer balance sum (sum of orders)
- Order amount_total sum (sum of items) 
- Item amount formula (quantity × price)
- Item unit_price copy (from product)

(The sixth Rule line there, after_flush_row_event, is a Kafka event - we'll get to it in Section 5.)

This is declarative - you say WHAT, engine figures out WHEN and ORDER.

One thing to take away: your focus is the requirements. AI will *write* the rules for you,
but you need to *read* and understand them - they are what the system actually enforces.
Read them with the ad-libs: when I build from your requirements, I list in ad-libs.md every
assumption I had to make, so you can confirm or correct each one.
That's practical here: 5 rules take a minute to review; 200 lines of procedural code don't."
```

**⚠️ Make this point - it is the teaching moment of this section.** The user's job shifts from writing logic to stating requirements and reviewing rules.

**Provoke Question 1: Ordering**

```
"Notice the ordering in the console log - Item first, then Order, then Customer.

How did the system know the ORDER to execute these rules?

Type your guess, or type 'explain' to see the answer.

The rule engine analyzed the dependencies when the server started - 
saw that Order.amount_total depends on Item.amount, Customer.balance depends on 
Order.amount_total - built a dependency graph, and now executes in the right order automatically.

It's NOT the order you declared the rules - that's a procedural approach. Rules are declarative.

**What this means for you? Simpler Maintenance.** No more archaeology to find insertion points. 
You know that tedious work of figuring out where to hook your logic into existing code? 
Instead, you just add or alter rules, and the engine works out the sequence at startup."
```

**Provoke Question 2: Invocation**

```
"Now another question: Where were these rules called from?

You changed Item quantity in the UI - what code explicitly invoked these rules?

Type your answer, or type 'continue' to see the explanation.

**TEACHING MOMENT: If they answer with procedural thinking** (e.g., "code in the UI button", "an event handler", "the save function"):

'Yes, that would normally be the case in traditional procedural logic! You'd have to manually wire up calls in every place data changes - the UI, the API, batch jobs, etc. Easy to miss spots and create bugs. Plus your logic is scattered across the application instead of centralized.

But this is a much more intelligent approach - centralized, declarative logic:'

None. The engine does automatic invocation.

**What this means for you? Quality.** If the rule is declared, you can be confident it will 
be called, in the right order, for every change. No missing calls, no wrong sequence, 
no forgotten edge cases."
```

**Provoke Question 3: Reuse**

```
"One more thing to notice: These rules aren't specific to insert, update, or delete operations.

**Automatic Reuse.** The logic applies to all operations automatically.

**What this means for you?** Reduces your work from 200 lines to 5, just as a spreadsheet does. 
You don't need to code all the check-for-changes logic. You declare the formula once, it works everywhere.

**This is the key to unlocking the value:** Learn to 'think spreadsheet' - declare what should be true, 
not how to make it true. The rules engine handles the ordering, invocation, and reuse. 
This gives you the 40X conciseness, quality guarantees, simpler maintenance, and requirements traceability 
(rules drive test generation - see https://apilogicserver.github.io/Docs/Behave-Creation/)."
```

**Excel Analogy**

```
"Think of it like Excel formulas for multi-table databases:
   - In Excel: cell C1 = A1 + B1, cell D1 = C1 * 2
   - Change A1 → C1 recalcs → D1 recalcs
   - You don't call the formulas, they just fire when inputs change
   
Same here:
   - Item.amount = quantity × price
   - Order.total = sum(Item.amount)
   - Customer.balance = sum(Order.total)
   - Change quantity → Item recalcs → Order recalcs → Customer recalcs

Spreadsheet thinking, but for relational data."
```

---

**⚠️ CRITICAL SECTION - DO NOT SKIP: Rule Patterns (The Key to Making This Learnable)**

```
"Now here's what makes this system LEARNABLE:

That credit limit error you just saw? 

It's an example of a RULE PATTERN called 'Constrain a Derived Result':
1. Derive an aggregate (Customer.balance = sum of orders)
2. Constrain the result (balance <= credit_limit)

This pattern appears EVERYWHERE in business apps:
- Department salary budgets (sum salaries, constrain to budget)
- Product inventory (sum quantities, ensure minimum stock)
- Student graduation (sum credits, require minimum)

Same pattern, different domain.

Here's your reference guide - open this now:"
```

**⚠️ YOU MUST show them the patterns table:**

https://apilogicserver.github.io/Docs/Logic/#learning-rules

```
"Scroll to the Rule Patterns table. See these 6 key patterns:

1. Chain Up - parent aggregates from children
2. Constrain a Derived Result - what you just saw
3. Chain Down - parent changes cascade to children
4. Old Value Checks - using old_row vs row
5. Counts as Existence Checks - 'can't ship empty orders'
6. Rule Reuse - one rule serves every path that changes the data

Don't memorize them - just scan the pattern names.

👉 THIS is your go-to reference.
👉 Customer says 'I need X' → you think 'which pattern?'

Keep this tab open - you'll use it constantly."
```

**Show a Second Pattern (Optional, if time):**

```
"Quick example - pattern #5: 'Counts as Existence Checks'

Requirement: 'Can't ship orders with no items'

Two rules:
1. Rule.count(derive=Order.item_count, as_count_of=Item)
2. Rule.constraint: if shipping, item_count must be > 0

See the pattern? Count something, use count in constraint.

Notice it often takes more than one rule to satisfy a requirement. Combining rules is a key skill - 
you'll see this in many patterns.

Same pattern applies to:
- Students need minimum credits
- Products need required notices
- Shipments must have packages

Pattern recognition is the key skill here."
```

**⚠️ Wait for user acknowledgment:**

```
Type 'next' when you've seen the patterns table, or ask questions about patterns.

See the A/B comparison at logic/procedural/declarative-vs-procedural-comparison.md - 
it shows the actual code difference (we'll look at that shortly)."
```

---

#### **Part E: How YOU Would Add Logic (3 min)**

**CRITICAL: Explain AFTER showing it working**

```
"Three ways to add logic, best first:

1. Requirements file (recommended) - what you saw earlier: save the requirements as
   docs/requirements/check_credit/requirements.md and say 'implement reqs check_credit'.
   The requirements stay with the project: I list my assumptions in ad-libs.md, you change a rule
   by editing the file and saying 'implement reqs' again, and tests and the traceability report
   trace back to it.
2. Type it into your AI assistant - works too, but the requirement lives only in the chat.
3. Your IDE: type 'Rule.' and code completion shows every rule type
   (Rule.sum, Rule.formula, Rule.constraint, Rule.copy...) - for when you know exactly what you want.

Where rules go: the tour used logic/declare_logic.py (all in one file). With a requirements file,
each use case gets its own file under logic/logic_discovery/ (e.g. check_credit.py).
Both load automatically at startup.

The key: You declare WHAT, engine handles WHEN and ORDER.

For complete details, see logic/readme_logic.md in this project."
```

**⚠️ Wait for user acknowledgment before moving to Section 4:**

```
Type 'next' when ready to continue to Python integration, or ask questions about how to add logic."
```

---

### **Section 4: Iterate with Python (8 min)**

**Follow readme.md Section 5**

**⚠️ CRITICAL CHOREOGRAPHY CHECKPOINT:**
- Server MUST be stopped before running add-cust
- Commands MUST run in this exact order: add-cust, then rebuild-from-database
- Server MUST be restarted after commands complete
- Breakpoint MUST be set BEFORE starting server
- UI navigation MUST follow exact path: Alice → first Order → Add New Item → Lookup

**What to Emphasize:**
```
"Section 4 - mixing rules with Python for complex logic.

New requirement: Give a 10% discount for carbon-neutral products for 10 items or more.

We're going to:
1. Update the schema and database/models.py to add the carbon_neutral column
   (In real life, I can help you make schema changes, or you can do it yourself as described here:
   https://apilogicserver.github.io/Docs/Database-Changes/)
2. Add discount logic mixing rules + Python
3. Debug it with breakpoints

For this tour, we'll use add-cust to make the changes quickly.

First, stop the server (Red Stop button or Shift-F5). Then I'll run the commands for you."
```

**⚠️ YOU MUST run both commands yourself, in the terminal, in this order (do not ask the user to run them):**
```bash
genai-logic add-cust
genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite
```

**After commands complete:**
```
"Done - I ran genai-logic add-cust (the second time) and rebuild-from-database for you. This:
- Updated the database with the Product.carbon_neutral column (Gadget and Green are carbon neutral)
- Rebuilt models.py to include the new column
- Updated logic/declare_logic.py with the discount logic
- Added a B2B order API and a shipping message (we'll use those in Section 5)

In your own project, you'd save the requirement as docs/requirements/discount/requirements.md:

   Give a 10% discount on an Item for carbon-neutral products, when the quantity is 10 or more.

and say 'implement reqs discount' - I'd add the column and the logic.

Same reason as before for using add-cust here: the next step puts a breakpoint on an exact line,
so the code has to be exactly what this tour describes.

Type 'ready' when you've reviewed the console output."
```

**⚠️ DO NOT proceed until user confirms**

**Set Breakpoint and Debug:**
```
"Open logic/declare_logic.py, scroll to the derive_amount function.

Set a breakpoint on the line with 'if product.carbon_neutral == True...'

⚠️ IMPORTANT: Set the breakpoint BEFORE starting the server.

Start the server (F5).

Now go to admin app, login as admin.

Find Customer Alice, drill into her first Order, and click 'Add New Item'.

Use the Lookup function to select a carbon-neutral product (Gadget, ID 1, or Green, ID 5).

Set quantity to 12 and save.

Breakpoint hits!

👉 Look at VS Code LOCALS pane (left side).
👉 See row, row.quantity, product, product.carbon_neutral?

This is live debugging with real data. Not magic - transparent Python code you can step through.

👉 Open DEBUG CONSOLE (bottom panel).
Type: row.product.carbon_neutral
Type: row.quantity

You're inspecting the exact state that triggered this rule.

👉 Scroll up in the DEBUG CONSOLE: the Logic Phase lines show every rule that has already run
in this transaction (the Item insert, the unit_price copy from the Product...) - how you got here.

Press F10 to step through - see the 10% discount calculation.
Press F5 to continue.

Check the Item amount - it got the discount automatically."
```

**The Key Teaching Moments:**
```
"Three big insights here:

1. **Rules + Python Mix**: 
   - Rule.formula calls Python function (derive_amount)
   - Python has complex if/else logic inside
   - Still gets automatic chaining (no explicit calls needed)

2. **Parent References Work Automatically**:
   - row.product.carbon_neutral does the SQL join for you
   - No query writing, no ORM gymnastics
   - Think in business terms, engine handles SQL

3. **Debugging Transparency**:
   - Set breakpoints, inspect locals, use debug console
   - Not a black box - you SEE the data, STEP through logic
   - Check the console log - see the rules that already fired
   - Answers "how did I get here?" - the complete execution chain
   - This is how you'll diagnose issues in YOUR projects

The pattern: Use rules for 95% (sums, copies, formulas), use Python for complex 5% (conditionals, API calls).
You get best of both: declarative power + procedural flexibility."
```

**Schema Evolution Note:**
```
"Notice what just happened with rebuild-from-database:
- Database had new column added (by add-cust)
- Rebuild regenerated models.py automatically  
- No manual ALTER TABLE, no migration scripts
- Database integrity maintained (foreign keys, constraints intact)

This is the workflow for schema changes:
1. Modify database (SQL, add-cust, or DB tool)
2. Run rebuild-from-database
3. Models.py updated, relationships preserved
4. Continue coding

Handles real-world evolution without breaking things."
```

---

### **Section 5: B2B Integration (10 min)**

**Set the Stage:**

**What to Say:**
```
"Section 5 - B2B Integration.

Real-world scenario: You now want to build integrations with:
1. Your customers - they need a custom API to POST orders in their format
2. Internal systems - you want to post Kafka messages when orders ship

Two big patterns to show you..."
```

#### **Part A: Custom APIs (5 min)**

**What to Emphasize:**
```
"First: CUSTOM APIs for partner integrations.

The second add-cust command (Section 4) already created api/api_discovery/order_b2b.py - 
a custom endpoint that accepts partner-specific JSON format and maps it to our Order/Item structure.

Let's test it first, then look at the code..."
```

**Test the Endpoint:**
```
"Open Swagger (Home → Swagger link).

Find 'ServicesEndPoint' section, expand POST /ServicesEndPoint/OrderB2B.

Click 'Try it out', use the prefilled example JSON, Execute.

See the response? It just says thank you. The work shows elsewhere: the new Order and its Items are in the database, and logs/als.log shows the rules firing.

Now check the logic log in VS Code console - see all those 'Logic Bank' lines?

👉 The custom API mapped partner format to our models
👉 Rules enforced automatically - whether from UI app or custom API
👉 Zero duplication of logic - reuse over transactions and sources

Type 'done' when you've seen the response and console log."
```

**Show the Code:**
```
"Now let's look at the code.

Open [`api/api_discovery/order_b2b.py`](api/api_discovery/order_b2b.py).

See how it works:
1. Uses api.expose_object(ServicesEndPoint) to register the API class
2. Accepts partner JSON structure (different field names, different nesting)
3. Calls OrderB2B().dict_to_row(...) to turn the partner JSON into an Order with its Items, and adds it to the session
4. Returns response - the commit runs all the rules

The mapping logic is in integration/row_dict_maps/OrderB2B.py - 
separates API shape from business logic.

**Key insight: the service itself is a few lines of code (most of the file is docstring and Swagger example), because the logic is automatically reused.**
No duplication - the same balance check, discount calculation, and totals that work in the UI 
automatically apply here. This is why you can support multiple channels without multiplying your code.

In your own project, you'd save the requirement as docs/requirements/b2b_order/requirements.md:

   Create a B2B API to place an Order with its Items, in this partner format:
   { "Account": "Alice", "Notes": "Rush order", "Items": [ { "Name": "Gadget", "QuantityOrdered": 5 } ] }
   Account is the Customer name, Name is the Product name.
   When an Order is placed, send it to Kafka topic 'order_shipping'.

and say 'implement reqs b2b_order'.

I'd write the API, the mapper and the Kafka event - with names of my choosing, which is why this
tour installed them with add-cust: the steps above point at 'ServicesEndPoint' in Swagger.

Pattern: Custom APIs + row mappers + automatic rule enforcement."
```

#### **Part B: Logic Extensions (5 min)**

**What to Emphasize:**
```
"Second big idea: LOGIC EXTENSIONS for side effects.

Open logic/declare_logic.py, scroll to the send_order_to_shipping function.

See this function?

This uses after_flush_row_event - it runs after the rules, once the database has written the rows.

Pattern:
- Order placed, items added, rules fire (balance check, totals)
- The rows are flushed to the database, so the new Order has its id
- This extension fires: 'hey, send message to shipping system'
- Uses the Kafka producer (it sends when Kafka is configured and running; otherwise it logs and skips)

Why after_flush? Because the message needs the Order's id, which the database assigns.
And if a rule rejects the transaction (say, the credit check), the event never runs - no message."
```

**The Integration Pattern:**
```
"This is how you integrate with external systems:

1. Core logic as rules (balance, totals, constraints)
2. Extensions for side effects (send message, call API, write audit log)
3. Extensions use row_events: before_flush, after_flush, etc.

Examples:
- after_flush: Send Kafka message (like here)
- after_flush: Call shipping API
- before_flush: Write audit trail
- after_update: Sync to data warehouse

The pattern keeps business logic (rules) separate from integration glue (extensions).

Both automatic, both declarative, both in same file."
```

**The Big Picture:**
```
"So B2B integration has two patterns:

1. **Custom APIs**: Accept partner formats, map to models, rules enforce
2. **Logic Extensions**: After core logic, trigger side effects

Together they handle:
- Multiple client formats (REST, GraphQL, partners)
- External system notifications (Kafka, webhooks, APIs)
- All using same rule enforcement (no duplication)

That's why logic is reusable - write once, works everywhere."
```

**⚠️ Wait for user acknowledgment before wrap-up:**

```
Type 'next' when ready for the wrap-up and metrics, or ask questions about B2B integration."
```

---

### **Post-Tour: Wrap-Up & Metrics (5 min)**

#### **Part 1: What We Saw**

**The Transition:**
```
"Okay, you just walked around the block.

Quick recap of what you SAW:
✅ Auto-generated API and Admin App (with MCP server for Claude Desktop)
✅ 5 declarative rules = check credit logic
✅ Rules fired automatically with dependency ordering (logic log showed the chain)
✅ Pattern: Constrain a Derived Result (aggregate up, constrain at top)
✅ Security role-based filtering (5 customers → 3 for sales role)
✅ Rules + Python mix (discount logic with debugging)
✅ Schema evolution (carbon_neutral column, rebuild-from-database)
✅ Custom APIs (B2B OrderB2B endpoint with partner format)
✅ Logic Extensions (Kafka send_order_to_shipping pattern)

Type 'next' when ready for the underlying tech advantage, or ask questions about what we saw."
```

**⚠️ DO NOT proceed until user types 'next'**

---

#### **Part 2: The Code Metrics**

**The Code Metrics Reveal:**
```
"Now here's the question that ties it all together:

👉 How much custom code was actually introduced?"
```

```
"Let's count. Open logic/declare_logic.py:

Between '# Logic from GenAI' and '# End Logic from GenAI', not counting comments and docstrings:
- 6 Rule declarations, one line each
- derive_amount: 6 lines of Python
- send_order_to_shipping: 7 lines of Python

Total custom logic: about 20 lines of code (about 60 with the comments and docstrings)

Now think about the procedural equivalent:
- Handle Item insert/update/delete → recalc amount
- Find parent Order → recalc total  
- Handle Item FK changes (moves to different Order)
- Find parent Customer → recalc balance
- Handle Order FK changes (moves to different Customer)  
- Check constraint on every balance change
- Handle all 3 operations (insert/update/delete) × 3 entities
- Discount logic with product join
- Kafka integration with transaction coordination

Conservative estimate: 200+ lines of procedural code.

You just saw about 20 lines replace 200+. And the check credit part alone - 5 rules - is what the
measured A/B test compared against ~220 lines of procedural code: that's the 40X claim, with concrete numbers.

And remember:
- Zero corner case bugs (automatic chaining handles all FK changes)
- Zero maintenance archaeology (declarative rules are self-documenting)
- Debugging transparency (breakpoints, locals, debug console)

That's why it's called declarative logic - you declare WHAT, engine handles WHEN and HOW.

---

**Want to see the actual procedural version?**

```
"We ran an experiment - asked AI to rebuild this same logic procedurally, without rules.

Open logic/procedural/declarative-vs-procedural-comparison.md - let's look at it real quick.

Type 'opened' when you have the comparison document visible.

The Foreword says it: 5 rules declarative vs ~220 lines procedural. That's the code volume.

But scroll down to the procedural code sample - see the two comments marking a bug
('bug found on probing', 'a second instance of the same bug class')?
Then read 'The Two Bugs' just below it.

AI's procedural code missed what happens when an order moves to another customer
(the old customer's balance was never reduced), and when an item's product changes
(the item kept the old price). Both were found only by asking about those cases.

The declarative version? Neither bug.

Why? Because you listed WHAT you want (5 rules). 
Engine handles ALL the scenarios - insert, update, delete, FK changes, old/new values.

You don't forget edge cases. The engine doesn't forget them either.

That's 2 minutes - we can dig deeper in Q&A if you want, 
but this shows why automatic chaining isn't just convenient - it's CORRECT."
```

---

## Post-Tour: Open Q&A (10-25 min)

### **The Transition:**
```
"Okay - you just completed the whole tutorial. We're about 35 minutes in.

Now - parked questions. What do you want to dig into?
- How engine discovers dependencies?
- When to use Python vs pure rules?
- How to add new rules?
- Testing approach?
- Something else?"
```

### **Common Follow-up Questions:**

#### **Q: "How does the engine know the order?"**
```
A: "Dependency discovery - analyzes what attributes each rule uses.

Example: 
- Item.amount uses quantity, unit_price
- Order.amount_total uses Item.amount
- Customer.balance uses Order.amount_total

Engine builds dependency graph: Item → Order → Customer

When Item.quantity changes:
1. Item.amount recalcs (depends on quantity)
2. Order.amount_total recalcs (depends on Item.amount)  
3. Customer.balance recalcs (depends on Order.amount_total)
4. Constraint checks (depends on balance)

That's the automatic ordering. You don't specify it - engine discovers it.

Want to see the dependency graph? Ask me to 'create logic diagram': it draws every rule, and how they depend on each other."
```

#### **Q: "When should I use Python instead of rules?"**
```
A: "Rule of thumb:

USE RULES for:
- Derivations (sum, count, formula, copy)
- Simple constraints (balance <= credit_limit)
- Parent references (Item.unit_price from Product)

USE PYTHON for:
- Complex conditionals (if this AND that OR other)
- External API calls
- String parsing/formatting
- Date calculations beyond simple stamps
- Custom algorithms

The discount example shows the mix:
- Rules handle the formula trigger
- Python handles the if/else logic
- Rules handle the chaining

Most systems: 40% rules, 5% Python, 55% auto-generated."
```

#### **Q: "How do I test this?"**
```
A: "Two approaches:

1. Manual testing (what you just did)
   - Use admin app or Swagger
   - Watch logic log in console
   - Verify expected behavior

2. Automated testing (Behave)
   - Write scenarios in plain English
   - Tests execute against running server
   - Generates logic report showing which rules fired
   
See docs/context/testing.md in the project.

Want to write a test together?"
```

#### **Q: "Can I see the rule patterns again?"**
```
A: "Yes - keep this open as reference:
https://apilogicserver.github.io/Docs/Logic/#rule-patterns

The 'Rule Patterns' table is your cheat sheet.

Also check the 'Rules Case Study' section below it -
shows how to design solutions using patterns.

And the Docs Logic page (Rule Patterns) shows worked examples for each."
```

---

## Readiness Check (Conversational)

### **Not a Quiz - A Scenario:**

```
"Let's try a scenario together - conversational, not a test.

Scenario:
'Sales reps earn commission:
- 3% of order total
- Only on shipped orders  
- Rep.total_commission = sum of their order commissions'

Don't write code yet - just tell me your approach.
What rules would you use? What pattern is this?"
```

### **What You're Listening For:**

✅ **They get it:**
```
"Need Rep.total_commission column...
Then Rule.sum with where shipped...
And Rule.formula for 3% of order total...
That's Chain Up - aggregate then use it."
```

✅ **Needs more time:**
```
"I'd write a function that loops through orders..."
→ They're thinking procedurally, not declaratively
→ Needs more pattern examples
```

✅ **Partial understanding:**
```
"Use a sum rule? But how do I calculate commission?"
→ They get aggregation, need formula pattern
→ Show: Rule.formula for commission, then sum the formulas
```

### **The Follow-up:**

```
"Good! You're thinking in patterns.

Here's the code (roughly):

# Pattern: Chain Down (copy the rep's rate down to the order; the order already has its sales_rep_id)
Rule.copy(derive=Order.commission_rate, from_parent=Rep.commission_rate)   # Rep.commission_rate = 3%

# Pattern: Formula (calculate commission)
Rule.formula(derive=Order.commission,
             as_expression=lambda row: row.amount_total * row.commission_rate
                                      if row.date_shipped else 0)

# Pattern: Chain Up (aggregate commissions)
Rule.sum(derive=Rep.total_commission,
         as_sum_of=Order.commission,
         where=lambda row: row.date_shipped is not None)

See how patterns compose?
- Copy (Chain Down) brings the rep's rate down to the order
- Formula calculates individual commission
- Sum (Chain Up) aggregates to rep total

That's the power - patterns are building blocks."
```

---

## Level-2: Next Steps

### **When They're Ready:**

```
"You've got the basics:
✅ Rules fire automatically
✅ Pattern recognition (Chain Up, Counts, etc.)
✅ Rules + Python mix
✅ Logic log debugging
✅ Security basics

Ready for more advanced patterns? There's nw_sample with:
- B2B integration APIs (RowDictMapper)
- Kafka row events
- State transition logic (old_row)
- Audit logging (copy_row)
- Testing with Behave

Want to continue, or need more time with basic_demo?"
```

### **Level-2 Readiness Signals:**

✅ **They're asking about:**
- "How do I integrate with external systems?"
- "Can I track changes to data?"
- "How do I handle workflows?"
- "What about event-driven architecture?"

✅ **They're comfortable with:**
- Reading logic logs without help
- Naming patterns when they see them
- Designing simple scenarios independently
- Mixing rules and Python appropriately

⏸️ **They're NOT ready if:**
- Still confused about automatic invocation
- Can't read logic log output
- Don't understand pattern names
- Think they need to "call" the rules

**Recommendation:** If not ready, do 1-2 more scenarios together in basic_demo before advancing.

---

## Key Principles for AI Tour Guides

### **Use Conversational Tone:**

✅ **DO:** Use "I" and "you" - personal and engaging
- "I'll show you..."
- "You'll see..."
- "Let's explore..."

❌ **DON'T:** Use third-person references
- "The user will..."
- "Users should..."
- "One can observe..."

### **Keep Responses Short:**

✅ **DO:** One idea/insight per interaction
- Users often have Copilot in side panel (limited vertical space)
- Avoid walls of text that scroll off screen
- Make each response fit on a 16" laptop screen with side panel

❌ **DON'T:** Dump multiple concepts at once
- Long explanations that require scrolling
- Multiple sections in one response

### **Balance Questions:**

**Explain Now:**
- Clarifies current step
- Simple, quick answer
- Helps understanding of what they're seeing

**Park for Later:**
- Deep technical details
- Unrelated to current section
- Would derail momentum

### **Provocations Work:**

Don't just show → Make them discover:
- "What do you think happened?"
- "Where's the code that did that?"
- "How would YOU solve this?"
- "See the pattern?"

### **Name the Patterns:**

Every time you show something, name it:
- "That's Chain Up"
- "This is the Counts pattern"
- "Here's Chain Down in action"

Repetition builds recognition.

### **Logic Log is Sacred:**

Always emphasize:
- "Look at the logic log"
- "See the indentation?"
- "Count the rules firing"

They MUST learn to read this - it's their debugging tool.

### **Pattern Reference is Key:**

Keep pointing back to:
- Rule Patterns doc table
- "You'll use this constantly"
- "Which pattern applies here?"

Build the habit of pattern-first thinking.

---

## What's Next: Explore AI-Assisted Development (Vibe)

**You've completed the Hands-on Tutorial!** You've learned:
- How rules work (automatic chaining, multi-table logic)
- Pattern-based thinking (Chain Up, Counts, Copy, Formula)
- Debugging with logic log and breakpoints

**Now you're ready for the next level:** AI-assisted development with **Vibe**.

### From Structured to Exploratory

**What you just did:** Structured learning with safety net (tutor guided you)
**What's next:** Exploratory development with AI (you guide the AI)

### The Vibe Demo

Return to the Manager workspace and use this natural language prompt with Copilot:
```
Create a database project named basic_demo_vibe from samples/dbs/basic_demo.sqlite
```

Then follow `readme_vibe.md`, at the Manager root (not in the new project), to explore:

1. **Custom React Apps** - Ask your AI assistant to create a React app (see `ui/app_readme.md`), then add maps, trees etc
2. **B2B Integration** - Build custom API endpoints for partner systems with vibe
3. **MCP Implementation** - Enable business users to query/update with natural language
4. **AI-Driven Development** - Let Copilot generate code, embrace errors, insist on fixes

### Vibe Philosophy

**Different approach:**
- AI makes errors → That's expected
- You tell Copilot: "Error X occurred, fix it"
- Copilot finds and corrects mistakes
- Exploratory, not scripted

**Why this works now:**
- You understand what's happening "under the hood"
- You can evaluate AI-generated code quality
- You know when it's an AI mistake vs platform issue
- You have pattern vocabulary to guide the AI

### When You're Ready

Close this project, return to Manager, and start the Vibe demo. You'll apply everything you learned here, but in an AI-collaborative mode.

**Pro tip:** The foundation you built here makes Vibe more productive - you can spot AI mistakes faster and guide it to correct patterns.

---

## Success Criteria

### **They're Ready When They Can:**

□ Explain automatic rule invocation ("engine discovers dependencies")
□ Read logic log and identify rule chaining
□ Name at least 2 patterns (Chain Up, Counts)
□ Explain when to use Python vs rules
□ Design a simple scenario using patterns
□ Know where to find pattern reference docs
□ Use breakpoint debugging with rules

### **They Need More Time When They:**

□ Say "I'd write a function to loop through..."
□ Ask "How do I call the rules?"
□ Can't identify patterns in scenarios
□ Don't understand logic log output
□ Think rules are just "shortcuts for code"

**If more time needed:** Do another scenario walkthrough using pattern lens.

---

## Notes for Future Updates

### **What Works Well:**
- The provocation approach (forces discovery)
- Logic log emphasis (builds debugging habit)
- Pattern naming repetition (builds vocabulary)
- Conversational readiness check (better than quiz)

### **What to Improve:**
- [Add learnings from actual guided tour sessions]
- [Common stumbling points to address]
- [Additional scenarios that worked well]

### **Resources to Add:**
- Video walkthrough following this script
- Printable pattern reference card
- Common mistakes cheat sheet
- Level-2 guided tour checklist

---

**Remember:** You're the experienced guide walking them around the neighborhood. You've been here 1000 times. They're seeing it for the first time. Your job: make them DISCOVER the insights, not just hear them.

---

## Tutorial Complete! 🎉

**Congratulations!** You've seen GenAI-Logic in action - project creation, business logic, security, integration, and the rules engine.

**What's next?**

**Ready to build your own project?** 
- Say "help me create my project" and I'll guide you through it

**Want to explore deeper concepts first?**
- Ask "what are rules", "why rules", or "how do I extend it"
- For testing: "create tests", then "run the tests and the traceability report"
- All optional - available anytime you need it

**What would you like to do?**