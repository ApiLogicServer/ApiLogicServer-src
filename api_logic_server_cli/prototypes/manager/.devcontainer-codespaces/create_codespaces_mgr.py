#!/usr/bin/env python3
"""
Recreate the codespaces_mgr checkout from this local-mgr + Codespaces-only overrides.
Run it with no arguments to see the options, the thinking, and what each branch uses now.

Usage (from this Manager root):
    python3 .devcontainer-codespaces/create_codespaces_mgr.py /path/to/org_git/codespaces_mgr [--dry-run|--push|--release]

    (no flag) : sync files into target, leave staged for manual review (does NOT commit/push)
    --dry-run : show what would be copied, apply no changes
    --push    : sync + commit + push to the target repo's `dev` branch (day-to-day update)
    --release : sync + commit + push to `dev`, then merge dev->main, tag main with the
                gold-source product version, bump .devcontainer/devcontainer.json (triggers
                the repo's "Configuration change" prebuild refresh), push main + tag,
                and leave the target checked out on `dev`.

Each branch uses its own Docker image (.devcontainer/For_VSCode.dockerfile, set by this script):
    dev  -> apilogicserver/api_logic_server_x:<version>   the beta, to test
    main -> apilogicserver/api_logic_server:<version>     the release (never :latest)
--push and --release first check that the image is on Docker Hub. docker/push_image.py puts it there.

What the sync does:
    1. Copy a scoped subset of local-mgr -> target (see SYNC_PATHS below).
       Excludes basic_demo/, scaffold/, tests/, dockers/, demo_customs/, demo_eai/, venv/.
       (.devcontainer-codespaces/ IS synced — it becomes .devcontainer/ in step 2)
    2. Apply Codespaces-only overrides:
       - rename .devcontainer-codespaces -> .devcontainer
       - CLAUDE.md.append  -> prepended to CLAUDE.md (idempotent)
       - gitignore.append  -> appended to .gitignore (idempotent)
       - README.md         -> strip front matter + <style> block; inject browser/CS notes
       - .vscode/settings.json -> python.defaultInterpreterPath -> /usr/local/bin/python
       - .vscode/launch.json  -> replaced with Codespaces-trimmed 2-config version
       - samples/*/. vscode/settings.json -> same interpreter patch
       - samples with a database/db_seeded.sqlite -> published with that original data, not rows
         left from running the sample here (local-mgr's own copy is not touched)
       - broken-link check: every [text](link) in synced *.md is verified against the
         just-synced target tree (i.e. what a Codespaces user actually has, not
         local-mgr's own samples/, which may differ — see local-mgr-is-user-truth).
         A bare https://apilogicserver.github.io/Docs/... link is the accepted fallback
         for samples not pre-built into cs-mgr, and is checked live (HEAD request).
         Anything resolving to neither aborts the push (--push/--release only; plain
         sync-no-flag mode does not check, since nothing is being published).

--release reads the product version from this sibling file (under org_git/, alongside
codespaces_mgr) rather than from any README front matter, since that's the file Val
actually bumps for a real release:
    org_git/ApiLogicServer-src/api_logic_server_cli/api_logic_server.py  (__version__ = "...")

CAUTION: a Codespace gets CE from two places, and they can disagree:
  - samples/*/.github/copilot-instructions.md in this repo         -> refreshed by --push / --release
  - the Docker image (used by `genai-logic create` in a Codespace) -> built from org_git/ApiLogicServer-src
    by docker/push_image.py, not by BLT, and not by this script
So a gold-source CE edit needs a BLT, then a new beta image, then --push.
"""

import sys
import json
import re
import shutil
import subprocess
import urllib.request
import urllib.error
from urllib.parse import unquote
from pathlib import Path

# ── paths ────────────────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).parent.resolve()
SRC_ROOT   = SCRIPT_DIR.parent          # Manager root
OVERRIDES  = SCRIPT_DIR                 # .devcontainer-codespaces/

SYNC_PATHS = [
    ".claude",
    ".devcontainer-codespaces",
    ".env",
    ".github",
    ".gitignore",
    ".vscode",
    "CLAUDE.md",
    "CodeSpaces.md",
    "README.md",
    "readme_vibe.md",
    "images",
    "samples",
    "system",
    "webgenai",
]

COPY_EXCLUDES = {
    ".git", "venv", ".venv", "__pycache__", "logs", ".DS_Store", ".devcontainer", ".obsidian",
}

# logs/ is in COPY_EXCLUDES (log files themselves shouldn't be committed to cs-mgr), but
# logs/readme.md is a git-tracked placeholder in gold source — its own content says "this
# directory must exist at startup" (RotatingFileHandler can't create its target dir
# otherwise). Every samples/*/logs/readme.md found in local-mgr is copied individually,
# discovered fresh each run rather than hand-listed, so a new sample project's logs/
# placeholder is never silently missed the way a static list would drift out of sync.
EXTRA_FILES = [
    str(p.relative_to(SRC_ROOT))
    for p in (SRC_ROOT / "samples").glob("**/logs/readme.md")   # recursive: samples are grouped one folder deeper
] + [
    # Curated files README.md links to directly (e.g. a sample rule-chain trace) —
    # genuinely need to exist alongside the readme.md placeholder above, so hand-listed
    # here rather than discovered: unlike readme.md, there's no fixed name/pattern to glob.
    "samples/basic_demo_logic_gov/logs/als-sample.log",
]

# ── helpers ──────────────────────────────────────────────────────────────────

def ignore_fn(dir_, names):
    return {n for n in names if n in COPY_EXCLUDES}


def copy_path(src: Path, dst: Path, dry_run: bool):
    if not src.exists():
        print(f"  (skip, not in local-mgr: {src.name})")
        return
    if dry_run:
        print(f"  [dry-run] would copy {src} -> {dst}")
        return
    if src.is_dir():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=ignore_fn)
        print(f"  ✅ {src.name}/")
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"  ✅ {src.name}")


def find_gold_version(target: Path) -> str:
    """Read __version__ from ApiLogicServer-src/api_logic_server_cli/api_logic_server.py.

    Located via target's own org_git/ ancestor — target (codespaces_mgr) is always a
    sibling of ApiLogicServer-src under org_git/, regardless of where local-mgr lives.
    """
    org_git = None
    for ancestor in [target] + list(target.parents):
        if ancestor.name == "org_git":
            org_git = ancestor
            break
    if org_git is None:
        raise SystemExit(
            f"ERROR: {target} is not under an org_git/ directory — "
            "can't locate ApiLogicServer-src as a sibling."
        )
    candidate = org_git / "ApiLogicServer-src" / "api_logic_server_cli" / "api_logic_server.py"
    if not candidate.exists():
        raise SystemExit(f"ERROR: expected gold-source version file not found: {candidate}")
    text = candidate.read_text()
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    if not m:
        raise SystemExit(f"ERROR: no __version__ line found in {candidate}")
    return m.group(1)


def run_git(args, cwd: Path, check=True):
    print(f"  $ git {' '.join(args)}")
    result = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
    if result.stdout.strip():
        print("    " + result.stdout.strip().replace("\n", "\n    "))
    if check and result.returncode != 0:
        print("    " + result.stderr.strip().replace("\n", "\n    "))
        raise SystemExit(f"ERROR: git {' '.join(args)} failed (exit {result.returncode})")
    return result


MD_LINK_RE = re.compile(r'\[[^\]]*\]\(([^)\s]+)\)')
DOCS_URL_PREFIX = "https://apilogicserver.github.io/Docs/"

# Links that are intentionally not present at sync time - not bugs. Currently just the
# Executable Requirements walkthrough's forward-reference to output the *reader* generates
# by running an earlier command in the same section (genai-logic genai --repaired-response=...),
# not a pre-built sample. Add new entries here only after confirming the same way (it doesn't
# exist because the reader hasn't run the command yet, not because the link is wrong).
ACCEPTED_BROKEN_LINKS = {
    "genai_demo_fixup_required/docs/fixup/",
}


def _url_exists(url: str) -> bool:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "create_codespaces_mgr.py"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status < 400
    except urllib.error.HTTPError as e:
        return e.code < 400
    except Exception:
        return False


def check_broken_links(target: Path) -> list:
    """Scan target/README.md for [text](link) targets and verify each one actually
    resolves - against the filesystem for local/relative links, or live (HEAD
    request) for https://apilogicserver.github.io/Docs/... links.

    `target` is the just-synced codespaces_mgr checkout - i.e. what a Codespaces user
    actually has (see local-mgr-is-user-truth memory: this is NOT the same tree as
    local-mgr's own samples/, which can differ - that mismatch is exactly what caused
    the bug this check exists to catch).

    Excluded as out of scope (a separate, pre-existing convention, not a same-repo
    relative link at all - resolved by the mkdocs site at build time, never meant to
    resolve on a filesystem): bare page references with no file extension, e.g.
    "Logic#declaring-rules" or "../Integration-MCP/".

    Returns a list of (file, link) tuples for anything that fails to resolve.
    """
    broken = []
    readme = target / "README.md"
    if not readme.exists():
        return broken
    text = readme.read_text(errors="ignore")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)  # authoring notes in comments show example links (e.g. images/...) - not real links
    for link in MD_LINK_RE.findall(text):
        if link in ACCEPTED_BROKEN_LINKS:
            continue
        if link.startswith(("#", "mailto:")):
            continue
        if link.startswith(DOCS_URL_PREFIX):
            if not _url_exists(link):
                broken.append((readme, link))
            continue
        if link.startswith(("http://", "https://")):
            continue  # other external links (GitHub images, raw URLs, etc.) - not this check's job
        link_path = unquote(link.split("#")[0])
        if not link_path:
            continue  # pure same-page anchor, e.g. "#section"
        if "." not in Path(link_path).name and not link_path.endswith("/"):
            continue  # bare mkdocs page reference (no extension) - resolved by the site, not the filesystem
        local_target = (readme.parent / link_path).resolve()
        if not local_target.exists():
            broken.append((readme, link))
    return broken


def patch_interpreter(path: Path):
    """Replace any python.defaultInterpreterPath value with /usr/local/bin/python."""
    text = path.read_text()
    new  = re.sub(
        r'"python\.defaultInterpreterPath":\s*"[^"]*"',
        '"python.defaultInterpreterPath": "/usr/local/bin/python"',
        text,
    )
    if new != text:
        path.write_text(new)
        return True
    return False


# ── Docker images: dev uses the beta, main the numbered release ──────────────

BETA_IMAGE    = "apilogicserver/api_logic_server_x"
RELEASE_IMAGE = "apilogicserver/api_logic_server"
DOCKERFILE    = ".devcontainer/For_VSCode.dockerfile"


def image_date(image: str, tag: str):
    """The day this image was pushed to Docker Hub, or None if there is no such tag."""
    try:
        with urllib.request.urlopen(f"https://hub.docker.com/v2/repositories/{image}/tags/{tag}", timeout=20) as reply:
            return json.load(reply)["last_updated"][:10]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def require_image(image: str, version: str, step: str):
    if not image_date(image, version):
        raise SystemExit(
            f"ERROR: {image}:{version} is not on Docker Hub, so Codespaces could not start. Nothing was changed.\n"
            f"       In org_git/ApiLogicServer-src, run first: python3 docker/push_image.py {step}"
        )


def set_image(target: Path, image: str, version: str):
    path = target / DOCKERFILE
    text, count = re.subn(r"^FROM .*$", f"FROM {image}:{version}", path.read_text(), flags=re.MULTILINE)
    if count != 1:
        raise SystemExit(f"ERROR: expected one FROM line in {path}, found {count}")
    path.write_text(text)
    print(f"  ✅ {DOCKERFILE} uses {image}:{version}")


# ── no arguments: the options, the thinking, the current state ───────────────

FLAGS = ("--dry-run", "--push", "--release")

HELP = """
Update codespaces_mgr (the GitHub repo that Codespaces opens) from this Manager. Source version: {version}

  python3 .devcontainer-codespaces/create_codespaces_mgr.py {target} <option>

  Option       What it does                                            When
  -----------  ------------------------------------------------------  ------------------------------
  --push       Updates dev, which uses api_logic_server_x (the beta)   To test in Codespaces
  --release    Same, then updates main, which uses the release image   The test passed
  --dry-run    Shows what would be copied                              To look first
  (none)       Copies the files, with no commit or push                To review the changes yourself

Now
  dev    uses {dev}
  main   uses {main}
  Docker Hub:  beta {version}: {beta}   release {version}: {release}

The thinking
  - Users get main. dev is where you test: the new samples, on the new product.
  - Each branch names a numbered image, so releasing here does not need :latest, which production systems may use.
  - The images come first: this stops if the one it needs is not on Docker Hub.
  - The order, for a new version (push_image.py is in org_git/ApiLogicServer-src/docker):
      BLT, commit and push  ->  push_image.py beta     ->  --push  ->  test a Codespace on dev
                            ->  push_image.py release  ->  --release
  - It copies this Manager, so run the BLT first. A sample with a db_seeded.sqlite is published with that original data;
    any other sample you have run goes out with the data you left in it. README changes belong in org_git/Docs/docs/Manager-readme.md.
"""


def show_options():
    target = next((a / "org_git/codespaces_mgr" for a in SRC_ROOT.parents if (a / "org_git/codespaces_mgr/.git").exists()), None)
    if target is None:
        raise SystemExit("Usage: create_codespaces_mgr.py /path/to/org_git/codespaces_mgr [--dry-run|--push|--release]")

    def git_out(*args):
        return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True).stdout

    def branch_image(branch):
        found = re.search(r"^FROM (.*)$", git_out("show", f"origin/{branch}:{DOCKERFILE}"), re.MULTILINE)
        image = found.group(1).strip() if found else "?"
        return image if ":" in image else f"{image}:latest"

    def pushed(image):
        date = image_date(image, version)
        return f"yes, pushed {date}" if date else "not yet"

    version = find_gold_version(target)
    git_out("fetch", "-q")
    print(HELP.format(version=version, target=target, dev=branch_image("dev"), main=branch_image("main"),
                      beta=pushed(BETA_IMAGE), release=pushed(RELEASE_IMAGE)))


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        show_options()
        return
    unknown = [each for each in sys.argv[2:] if each not in FLAGS]
    if sys.argv[1].startswith("-") or unknown:
        show_options()
        raise SystemExit(f"Not an option: {' '.join(unknown)}" if unknown else "Give the codespaces_mgr folder first, as shown above")

    target  = Path(sys.argv[1]).resolve()
    dry_run = "--dry-run" in sys.argv
    push    = "--push" in sys.argv
    release = "--release" in sys.argv

    if not (target / ".git").exists():
        print(f"ERROR: {target} does not look like a git checkout (no .git) — refusing.")
        sys.exit(1)

    # Guard: samples ship as samples.zip in the built package and `genai-logic start` expands them
    # into the Manager. Every samples/** glob below returns nothing, silently, if that never happened
    # (the result would be a cs-mgr with no samples and unpatched settings).
    samples_dir = SRC_ROOT / "samples"
    if not (samples_dir / "basic_demo_sample").is_dir():    # also catches a half-extracted tree
        print(f"ERROR: {samples_dir} is missing or incomplete (no basic_demo_sample) — refusing.\n"
              f"       Run `genai-logic start --clean` in the local Manager to expand samples, then re-run.")
        sys.exit(1)

    gold_version = find_gold_version(target)
    if push or release:
        require_image(BETA_IMAGE, gold_version, "beta")
        if release:
            require_image(RELEASE_IMAGE, gold_version, "release")
        status = run_git(["status", "--porcelain"], cwd=target).stdout
        if status.strip():
            raise SystemExit(
                f"ERROR: {target} has uncommitted changes before the sync even starts — "
                "commit, stash, or discard them first, then re-run."
            )
        run_git(["checkout", "dev"], cwd=target)
        run_git(["pull", "--ff-only", "origin", "dev"], cwd=target)

    print(f"Source (local-mgr): {SRC_ROOT}")
    print(f"Target (codespaces_mgr): {target}")
    if dry_run:
        print("Mode: DRY RUN — no changes will be made")
    print()

    # ── Step 1: sync scoped subset ────────────────────────────────────────────
    print("Step 1: Syncing scoped subset...")
    for p in SYNC_PATHS:
        copy_path(SRC_ROOT / p, target / p, dry_run)
    for f in EXTRA_FILES:
        copy_path(SRC_ROOT / f, target / f, dry_run)

    if dry_run:
        print("\nDry run complete — no overrides applied.")
        return

    print()

    # ── Step 2: Codespaces-only overrides ────────────────────────────────────

    # .devcontainer-codespaces/ -> .devcontainer/
    print("Step 2a: Renaming .devcontainer-codespaces -> .devcontainer...")
    dc_src = target / ".devcontainer-codespaces"
    dc_dst = target / ".devcontainer"
    if dc_dst.exists():
        shutil.rmtree(dc_dst)
    dc_src.rename(dc_dst)
    print("  ✅ .devcontainer/")
    set_image(target, BETA_IMAGE, gold_version)     # dev; --release sets main's own, after the merge

    # CLAUDE.md — prepend Codespaces venv warning after title line
    print("Step 2b: Applying CLAUDE.md override...")
    claude_path   = target / "CLAUDE.md"
    claude_append = (OVERRIDES / "CLAUDE.md.append").read_text()
    claude_text   = claude_path.read_text()
    if "ApiLogicServer is pre-installed globally" not in claude_text:
        lines      = claude_text.splitlines(keepends=True)
        title_line = lines[0]
        rest       = "".join(lines[1:])
        claude_path.write_text(title_line + "\n" + claude_append + "\n" + rest)
        print("  ✅ CLAUDE.md prepended")
    else:
        print("  (already present, skipped)")

    # .gitignore — append .venv/ if not present
    print("Step 2c: Applying .gitignore override...")
    gi_path   = target / ".gitignore"
    gi_append = (OVERRIDES / "gitignore.append").read_text()
    gi_text   = gi_path.read_text()
    if ".venv/" not in gi_text.splitlines():
        if not gi_text.endswith("\n"):
            gi_path.write_text(gi_text + "\n")
        with gi_path.open("a") as f:
            f.write(gi_append)
        print("  ✅ .gitignore appended")
    else:
        print("  (already present, skipped)")

    # README.md — strip front matter + style block, inject CS/browser notes
    print("Step 2d: Patching README.md...")
    readme_path = target / "README.md"
    readme      = readme_path.read_text()

    # Strip YAML front matter
    readme = re.sub(r"^---\n.*?\n---\n", "", readme, count=1, flags=re.DOTALL)
    # Strip <style>...</style>
    readme = re.sub(r"<style>.*?</style>\n?", "", readme, count=1, flags=re.DOTALL)
    # Strip any leading blank lines left by the above
    readme = readme.lstrip("\n")
    print("  ✅ Front matter and style block stripped")

    # Inject Codespaces + browser notes right after the CODESPACES-INSERT-POINT sentinel
    # comment (idempotent). The README's gold-source heading text/emoji changes
    # independently of this script (org_git/Docs), so anchor on the sentinel comment,
    # not on any heading wording or emoji — that's exactly what the sentinel is for.
    sentinel_re = re.compile(r"<!-- CODESPACES-INSERT-POINT:[^>]*-->")
    if "Use Chrome or Edge" not in readme:
        cs_note = (
            "\n&nbsp;\n\n"
            "You're already running in GitHub Codespaces — a cloud VS Code environment "
            "in your browser. Nothing to install. (Use Chrome or Edge — Safari has known "
            "compatibility issues with VS Code in the browser.)\n\n"
            "**No Docker or Podman in a Codespace.** The EAI demo script "
            "([samples/requirements/demo_eai/create_script.txt](samples/requirements/demo_eai/create_script.txt)) "
            "notices that, tells you so up front, and runs in degraded mode: SQL authentication, and Kafka tested "
            "through the debug endpoint. It never needs a container.\n"
        )
        match = sentinel_re.search(readme)
        if not match:
            raise SystemExit(
                "ERROR: no CODESPACES-INSERT-POINT sentinel comment found in README.md — "
                "the sentinel itself must have been removed/renamed; restore it (see "
                "dev-architecture.md's 'F5 Simple Browser auto-open' / Codespaces sections) "
                "or update this script's sentinel_re pattern to match."
            )
        readme = readme[:match.end()] + cs_note + readme[match.end():]
        print("  ✅ Codespaces + browser notes injected")
    else:
        print("  (notes already present, skipped)")

    # Codespaces-specific wording. Both variants live in gold source (Docs Manager-readme.md), in HTML comments:
    # a LOCAL-MGR-ONLY block renders everywhere except here, so it is removed; a CODESPACES-ONLY block is
    # hidden everywhere except here, so it is revealed. The two are independent: either can appear without the
    # other. (Until Dec 2026 the reveal ran only if a LOCAL-MGR-ONLY block was present; when the README's last one
    # went away, the Codespaces notes silently stayed hidden.) Blocks, not text patterns, so wording can change freely.
    local_mgr_re = re.compile(
        r"<!-- LOCAL-MGR-ONLY-START -->\n.*?\n<!-- LOCAL-MGR-ONLY-END -->\n?",
        re.DOTALL,
    )
    codespaces_re = re.compile(
        r"<!-- CODESPACES-ONLY-START\n(.*?)\nCODESPACES-ONLY-END -->\n?",
        re.DOTALL,
    )
    readme, removed = local_mgr_re.subn("", readme)
    readme, revealed = codespaces_re.subn(lambda m: m.group(1) + "\n", readme)
    print(f"  ✅ Codespaces wording: {revealed} Codespaces-only note(s) revealed, {removed} local-only removed")

    readme_path.write_text(readme)

    # .vscode/settings.json — global interpreter (Manager root)
    print("Step 2e: Patching .vscode/settings.json (Manager root)...")
    settings = target / ".vscode" / "settings.json"
    if patch_interpreter(settings):
        print("  ✅ Manager root settings.json patched")
    else:
        print("  (already correct, skipped)")

    # .vscode/launch.json — replace with Codespaces-trimmed 2-config version
    print("Step 2f: Replacing .vscode/launch.json with Codespaces-trimmed version...")
    shutil.copy2(OVERRIDES / "launch.json", target / ".vscode" / "launch.json")
    print("  ✅ launch.json replaced")

    # samples/*/. vscode/settings.json — global interpreter for all samples
    print("Step 2g: Patching samples/*/. vscode/settings.json...")
    for f in sorted((target / "samples").glob("**/.vscode/settings.json")):   # recursive: samples are grouped one folder deeper
        if patch_interpreter(f):
            print(f"  ✅ {f.parent.parent.relative_to(target / 'samples')}")

    # samples/**/database/db_seeded.sqlite — publish the original data, not rows left from running the sample here
    print("Step 2g2: Restoring samples' original data (target only)...")
    for f in sorted((target / "samples").glob("**/database/db_seeded.sqlite")):
        shutil.copy2(f, f.with_name("db.sqlite"))
        print(f"  ✅ {f.parent.parent.relative_to(target / 'samples')}")

    if not push and not release:
        print()
        print("Done. Review changes in target, then commit and push:")
        print(f"  cd {target} && git status")
        return

    # ── Step 2h: broken-link check (local first, Docs URL fallback) ──────────
    print()
    print("Step 2h: Checking for broken links (local samples/, else apilogicserver.github.io/Docs/)...")
    broken = check_broken_links(target)
    if broken:
        print(f"  ❌ {len(broken)} broken link(s) found:")
        for md_file, link in broken:
            print(f"     {md_file.relative_to(target)}: {link}")
        raise SystemExit(
            "ERROR: broken links found in synced markdown - fix in local-mgr (or its "
            "gold Docs source) before pushing to cs-mgr. See list above."
        )
    print("  ✅ no broken links")

    # ── Step 3: commit + push to dev ─────────────────────────────────────────
    print()
    print("Step 3: Committing + pushing to dev...")
    run_git(["add", "-A"], cwd=target)
    status = run_git(["status", "--porcelain"], cwd=target).stdout
    if not status.strip():
        print("  (nothing changed — dev already up to date with local-mgr)")
    else:
        run_git(["commit", "-m", f"Sync from local-mgr (gold v{gold_version})"], cwd=target)
        run_git(["push", "origin", "dev"], cwd=target)
        print("  ✅ pushed to dev")

    if not release:
        print()
        print(f"Done — {target} is on dev, pushed. Re-run with --release to publish to main.")
        return

    # ── Step 4: release — merge to main, tag, bump prebuild trigger ─────────
    print()
    print("Step 4: Releasing — merging dev -> main...")
    existing_tags = run_git(["tag", "-l"], cwd=target).stdout.split()
    tag_already_exists = gold_version in existing_tags
    if tag_already_exists:
        print(
            f"  (gold version '{gold_version}' already tagged — releasing content-only "
            f"changes without a new version tag)"
        )

    run_git(["checkout", "main"], cwd=target)
    run_git(["pull", "--ff-only", "origin", "main"], cwd=target)
    merge = run_git(["merge", "dev", "--no-edit"], cwd=target, check=False)
    if merge.returncode != 0:
        raise SystemExit(
            "ERROR: merge dev -> main failed (likely a conflict). Repo is left mid-merge on "
            "main — resolve manually, or `git merge --abort` and re-run --release.\n"
            + merge.stderr
        )

    # Touch devcontainer.json to fire the prebuild trigger. This line is disposable —
    # it's NOT the version record (the git tag is); the next ordinary --push overwrites
    # this file wholesale from local-mgr's untouched copy, which is fine, since this
    # comment's only job is to differ from main's current content at release time.
    devcontainer_json = target / ".devcontainer" / "devcontainer.json"
    text = devcontainer_json.read_text()
    bump_re = re.compile(r'^// prebuild trigger bump: .*\n', re.MULTILINE)
    text = bump_re.sub("", text)
    text = f"// prebuild trigger bump: release {gold_version}\n" + text
    devcontainer_json.write_text(text)
    set_image(target, RELEASE_IMAGE, gold_version)
    run_git(["add", ".devcontainer/devcontainer.json", DOCKERFILE], cwd=target)
    run_git(["commit", "-m", f"Release {gold_version}: bump devcontainer.json to refresh prebuild"], cwd=target)

    run_git(["push", "origin", "main"], cwd=target)
    if not tag_already_exists:
        run_git(["tag", gold_version], cwd=target)
        run_git(["push", "origin", gold_version], cwd=target)

    run_git(["checkout", "dev"], cwd=target)
    run_git(["merge", "main", "--no-edit"], cwd=target)
    set_image(target, BETA_IMAGE, gold_version)     # the merge brought main's image to dev: put dev's back
    run_git(["commit", "-m", f"dev uses the beta image ({gold_version})", DOCKERFILE], cwd=target)
    run_git(["push", "origin", "dev"], cwd=target)

    print()
    print(f"✅ Released {gold_version}: dev -> main merged, tagged, pushed.")
    print(f"   {target} is left on dev.")
    print("   Prebuild refresh should start automatically (devcontainer.json changed on main).")


if __name__ == "__main__":
    main()
