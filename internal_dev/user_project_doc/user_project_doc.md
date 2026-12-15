# User Project Doc: improvements

Goal: a project's docs (`readme.md`, `docs/`, Admin App landing page, Requirements Traceability Report) explain *this system* to its readers, including executives. Selling GenAI-Logic is the Manager's job now, not the project's.

## First: set the format on demo_eai

The README's "study this one" sample. Work on the built project `samples/basic_demo_eai` (readme, key image `demo-eai.png`, report), then check that a fresh build from `samples/requirements/demo_eai/create_script.txt` gets the same result by itself (item 0's "implement reqs" gap). The result is the reference for items 0-6.

## 0. Source of truth: the readme's tldr

The project exposes two things: **the summary** and **the key diagram**. Both live in the tldr at the top of `readme.md` (as the samples already do); everything else (report, landing page) reads them from there.

- **One rule for samples and customer projects:** the tldr's **"What it is:"** paragraph is the summary; the tldr's first image is the key diagram. Customer projects also get a one-line **"How it's created:"** written by the build (eg "Built from the requirements in `docs/requirements/`; see `project_creation_report.md`"): provenance, for an executive or auditor. "What to learn from it" is sample-only. The report takes "What it is", "How it's created" and the image; the Admin App landing page takes only "What it is" and the image (app users don't care how it was built).
- **Layout (decided Dec 13, model: basic_demo_eai readme):** `<blockquote>`, key image first in a right-floated `<div>` (~400px), the paragraphs beside it, `clear: both` at the end.
- **Written by** create (a factual first version), then Method 4 or "implement reqs", only while the `TLDR_GENERATED` marker is there; they remove it, and after that the user owns it. The user refreshes it when the rules change.
- **Readme template:** the tldr replaces today's "📋 Project Summary" section (`readme_standard.md` / Manager CE STEP 5c2).
- **Report extractor:** `project_summary()` in `requirements_traceability_report.py` looks for the "What it is:" paragraph, not a Summary/Overview heading (creation prompt stays the fallback).
- **Format for customer projects:** plain markdown (bold label, paragraph, image) that renders in plain VS Code preview and on GitHub. The samples' indented tldr blocks look right only in Markdown Preview Enhanced; the report goes to readers who won't have it.
- **Which readme:** `readme.md` for every project. Demo-named projects fetch theirs from Docs, so those need the tldr too (item 6).
- **Image link, as written:** samples keep their Docs URL (`raw.githubusercontent.com/ApiLogicServer/Docs/...`): it works in the readme, the report and the landing page, so no copy to drift. New projects use a local file (item 1). Copy locally only if an offline / air-gapped customer needs it.
- **User's own diagram:** the requirements package is laid out like the project, so the image goes in its `docs/images/` (demo_eai: `samples/requirements/demo_eai/docs/images/demo-eai.png`, referenced first in its `requirements.md` 1.3, Dec 13). Convention: the first image `requirements.md` references is the key image. "implement reqs" copies `docs/images/` into the project and puts that image in the readme's Summary section. No image: the generated key image (item 1).
- **Done Dec 13 (gold, untested by a real create):** base readme 3.17 opens with the tldr carrying a `TLDR_GENERATED` marker; `genai-logic create` fills "What it is" from the database (`create_readme.fill_tldr`, called from `api_logic_server.py` after the models are built); Method 4 (Manager CE 2.51, STEP 5c2) and "implement reqs" (project CE 3.86, STEP 7) replace "What it is", add the key image and remove the marker. No marker (samples, Docs-fetched demo readmes, user edits): never touched. Old projects keep `PROJECT_SUMMARY_PLACEHOLDER`, which the report still recognizes.

## 1. Key image per project

- Every project gets one key image, generated from its requirements (as WebGenAI did; all samples have one).
- Stored in the project (eg `docs/images/key_image.png`) and referenced from the Summary section (item 0).
- Created at project creation (Method 4 STEP 5), and refreshable on request. Optional: no image service, no image.

## 2. Use the image

- `readme.md`: in the Project Summary section.
- Requirements Traceability Report: in its new tldr (item 4).

## 3. Redesign the Admin App landing page

- Replace the product pitch with this project: key image, project summary, diagram, all from item 0.
- **First cut, Dec 13 (for review):** `prototypes/base/ui/admin/home.js` frames `/project_summary` (new `prototypes/base/api/api_discovery/project_summary.py`), which renders the readme TL;DR at request time (edit the readme, refresh); Mermaid key diagrams load mermaid.js from a CDN (offline: the diagram source shows). Below it, one line of developer links (Swagger, MCP, customize, stop). Tried on BLT `samples/data_modeling/basic_demo_states`. Open: samples with their own home.js (nw dashboard, basic_demo_eai) need the summary merged into theirs; `/project_summary` is not behind security (it shows only the readme TL;DR).
- **Dec 13-14:** `home.js` is three parts: `summary`, `dashboard` (an empty slot: "implement reqs" sets `const dashboard`, `queries_dashboards.md` 1.9), `dev_links`. Rendered at request time, so a readme edit shows on refresh. Landing page shows "What it is" and the key image only.
- **Admin App theme:** `admin_theme` in the Manager's `system/style-guide.yaml` (copied into each new project's `admin.yaml`, `settings.style_guide`); the app uses it unless the user picks a theme ("Project default" in the picker). SRA rebuilt; documented in Docs `Admin-Customization.md`.

## 4. Make the Requirements Traceability Report exec-friendly

Fit for an executive audience (eg Rick's catalog). Today it is complete but hard to read.

- **Start with a tldr**: key image, project summary, diagram (item 0).
- **Management topics first**: requirements implemented and tested, declarative share, open assumptions (ad-libs), risks, and **what this system feeds and depends on** (lineage, item 5).
- **Integration diagram** (mermaid): APIs and messages in and out (Kafka topics, custom endpoints, MCP). Generated from the project, no AI.
- **Collapse dev-team detail** (`<details>`): rule listings, traces, per-scenario test logs, so they are there but don't overwhelm.
- **Name: Requirements Traceability Report (RTR)**, in the title so every outline shows it. The Traceability matrix says it is the RTM auditors expect. Use "RTR" in Docs and CEs as they are touched (not done).
- **The pitch, as the subtitle (Dec 14):** *Unlike most requirements documents, this one cannot drift from what the system actually does: it is generated from the running system. Each requirement below is implemented by the rules shown beside it, and proven by tests, each with the log of the rules it ran.* Not said, but the point: it gives managers something to manage (status they can track) that they otherwise don't get.
- **Done, Dec 13-14 (generator 2.37, gold; basic_demo_eai and basic_demo_states regenerated):**
    - top: title, subtitle, the readme TL;DR ("About this system": What it is, How it's created, key image), project line.
    - At a Glance: **Executive Summary** (`###`, so the outline lists it) over the bold verdict and an Item / Status table: last test run, rules, **Rule coverage** (N of M rules ran in tests; names the *requirements* of rules that did not, not their code), **AI judgment calls** (ad-libs 🔴 / 🟡, linked), security, messages and APIs, Kafka. Then "What flows in and out" (mermaid; topics both published and consumed left out, reads grouped by purpose).
    - **Drift check:** a requirement whose `requirements.md` is newer than its logic files (by > 60 s) turns the verdict ⚠ and gets a row ("edited after their rules"). File dates only: a fresh clone flags nothing.
    - Cover text moved into the Background fold; no "(s)" plurals; no empty table header rows.
    - Data Model: **Ontology and Lineage** (`###`, beside Derived columns): links `docs/ontology/` (from `ontology_gv.py`) or says to ask for *create the ontology*, then the OpenLineage heads-up (item 5).
    - Fixed: a Kafka publish (`send_row_to_kafka`) counts as run (the producer logs `{publish_kafka_message: ...}` on the row, not a RowEvent).
- **Decided: no generated TOC move.** The Contents list stays where it is; outlines (Markdown Preview Enhanced's sidebar, GitHub's) come from the headings, so anything that must be in the TOC gets a heading.
- **Idea, not started:** trend over time (eg "4 judgment calls to review last month, 9 now"): a small history file written by each run. Wait until someone asks.

## 5. Export lineage as OpenLineage

- Google's Knowledge Catalog (renamed Dataplex Universal Catalog, Apr 2026) imports OpenLineage events through its Data Lineage API. OpenLineage is an open standard, so this is not Google-only.
- The ontology generator (`ontology_gv.py`) already writes `docs/ontology/lineage.json`; add an OpenLineage export (column-lineage facet) beside it.
- The point for Rick: a catalog infers dependencies; rules declare them, so impact analysis is exact. Complement the catalog; don't call ourselves one.
- Relevant to FedEx's move to Google Cloud: "the rules show up in your catalog."
- Later, Google-only: publish requirements, rules and derived columns as custom aspects via a metadata import file (precedent: Google already imports dbt metadata).
- Check first: how well the column-lineage facet expresses derivations (sum, count, formula), not just copies.
- **Status Dec 14: nothing exported yet.** The report says it is planned (heads-up in Ontology and Lineage: OpenLineage, imported by Google Knowledge Catalog, Atlan, Marquez; why: rules declare lineage, so catalog impact analysis is exact). basic_demo_eai now ships `docs/ontology/` (gold).
- Check before showing Rick the ontology page: it marks 11 of basic_demo_eai's 15 rules "inferred" (judgment calls), because `ontology_gv.py` counts a rule as specified only when it matches a requirement line, and Gherkin requirements rarely do. Likely overstated.

## 5b. Recommend Markdown Preview Enhanced

- Works-better-with, never depends-on. Not recommended anywhere today.
- The samples' tldr is a mkdocs admonition (`!!! pied-piper "..."` + 4-space-indented body, in `Docs/docs/Sample-Basic-EAI.md`). The readme conversion swaps the `!!!` line for a bold line but keeps the indent, so plain preview and GitHub show a code block. **Decided (Dec 13, screenshots of `samples/basic_demo_eai/readme_blockquote.md`):** `<blockquote>` (blank lines inside, body not indented) renders the same in plain preview and Markdown Preview Enhanced. Fix in `copy_md` (`create_from_model/api_logic_server_utils.py`): turn each admonition into a `<blockquote>` with its title in bold. That fixes every Docs-fetched sample readme at once; check the other admonitions in those pages convert cleanly. Customer-project tldrs use the same `<blockquote>`. With that, the extension is a nice-to-have.
- Add `shd101wyy.markdown-preview-enhanced` to `.vscode/extensions.json` "recommendations" in the Manager and project prototypes (VS Code then offers it), and to the Codespaces devcontainer's extensions (installed automatically). Mention it in the express install docs.

## 5c. Small key diagram, right-floated, click to enlarge

Model: `Docs/docs/Sample-Basic-States.md` tldr (mermaid in `<div style="float: right; width: 330px" markdown>`; glightbox in mkdocs.yml enlarges images on click).

- Docs: as on the States page. Note glightbox enlarges images; check whether it enlarges a mermaid diagram too.
- Readme and report (VS Code, GitHub, exports): no lightbox, and GitHub strips `style`, so the float is lost there (diagram goes full width: acceptable). For an image use `<a href="img"><img src="img" align="right" width="330"></a>`: GitHub and VS Code honour `align`, and a click opens the full image. `copy_md` converts the `<div style=float>` to this when the content is an image.
- Checked Dec 13 (`samples/data_modeling/basic_demo_states/readme_blockquote.md`): `<blockquote>` with the floated mermaid `<div>` inside renders in both plain preview and MPE, mermaid included. GitHub also checked: renders, mermaid included (full width, float stripped; GitHub adds its own pan/zoom controls). Settled.
- Side issue seen on GitHub: the readme's mkdocs-only `<style> -typeset h1 ... </style>` block shows as text at the top. `copy_md` should drop it (it does nothing outside mkdocs).
- **Done Dec 13:** `copy_md` converts admonitions to `<blockquote>` and drops `<style>`. Regenerated `samples/basic_demo_eai` and `samples/data_modeling/basic_demo_states` readmes. Other sample readmes pick it up at their next refresh (item 6).
- Why the sample tldrs looked broken: MPE renders the Docs source's `!!!` admonition, but `copy_md` drops the `!!!` line and keeps the indent, so the readme's tldr is an indented code block in every viewer.

## 6. Bring the samples into compliance (after the convention is settled)

- A small checker (script) that reports, per sample: tldr / summary present, key image found, image link resolves. Run it once to get the work list, and again in BLT so new samples stay compliant.
- Fix gaps where the readme comes from: Docs-fetched demo readmes in `org_git/Docs`, the others in `prototypes/manager/samples/*`. Seen so far: `demo_customs_surtax` has no image at all; `basic_demo_ai_rules-supplier`'s first image is a creation screenshot, not a system picture.
- Then regenerate each sample's Requirements Traceability Report with the new generator (only basic_demo_eai and basic_demo_states have 2.37; the other gold samples carry older copies). Their `logs/behave.log` is not kept, so run the tests first, or the report loses its results.
- Also check: `admin.yaml` lists every table (four samples had an unswapped `admin-merge.yaml`, fixed Dec 13); `.gitignore` has `docs/requirements/transmittal/` (base, basic_demo_eai, basic_demo_states done).

## 7. Send the RTR: transmittal

- **Done Dec 14 (2.37):** `python requirements_traceability_report.py transmittal` writes `docs/requirements/transmittal/<project>-RTR-<date>.html`: one file, images embedded, mermaid drawn, project files shown by name, a banner saying it is a dated copy; folds open when printed (PDF). Checked in Chrome on basic_demo_eai (1.2 MB). Folder is git-ignored.
- **Decided:** HTML for the reader (an exec has no markdown viewer); no zip (the repo, or GitHub's rendering, serves auditors and engineers). The dated name records what was sent.
- **Ask W:** the page loads marked and mermaid from a CDN (jsdelivr) when opened; offline it shows the plain text. A locked-down network may block that: embedding both adds ~3 MB.

## Open questions

- Image generation: which model/service.
- ~~Marker for AI-written vs user-edited summary~~: decided, `TLDR_GENERATED` (item 0).
- ~~Landing page: rendered at startup or generated once?~~: decided, at request time (item 3).
- Transmittal offline: CDN or embedded scripts (item 7, ask W).
