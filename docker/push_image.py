#!/usr/bin/env python3
"""
Publish the Docker images. Run it with no arguments to see the options, the thinking, and what is published now.
"""
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BETA, RELEASE = "apilogicserver/api_logic_server_x", "apilogicserver/api_logic_server"
PLATFORMS = "linux/arm64,linux/amd64"
DRY_RUN = "--dry-run" in sys.argv


def stop(why: str):
    raise SystemExit(f"\nStopped, nothing published: {why}\n")


def source_version() -> str:
    text = (ROOT / "api_logic_server_cli/api_logic_server.py").read_text()
    found = re.search(r'^__version__ = "([^"]+)"', text, re.MULTILINE)
    return found.group(1) if found else stop("no __version__ in api_logic_server_cli/api_logic_server.py")


def tag_info(image: str, tag: str):
    """what Docker Hub has for this tag: (date, ids of its images), or None if there is no such tag"""
    try:
        with urllib.request.urlopen(f"https://hub.docker.com/v2/repositories/{image}/tags/{tag}", timeout=20) as reply:
            found = json.load(reply)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    return found["last_updated"][:10], {each["digest"] for each in found["images"] if each["architecture"] in ("amd64", "arm64")}


def version_of_latest(image: str) -> str:
    """the numbered tag that is the same image as :latest"""
    latest = tag_info(image, "latest")
    if not latest:
        return "none"
    with urllib.request.urlopen(f"https://hub.docker.com/v2/repositories/{image}/tags?page_size=50", timeout=20) as reply:
        for each in json.load(reply)["results"]:
            if each["name"] != "latest" and latest[1] & {one["digest"] for one in each["images"]}:
                return f"{each['name']} (pushed {latest[0]})"
    return f"not one of the numbered images (pushed {latest[0]})"


def run(*command: str):
    print("\n$ " + " ".join(command), flush=True)
    if not DRY_RUN and subprocess.run(command, cwd=ROOT).returncode != 0:
        raise SystemExit("\nThat command failed: see above\n")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


HELP = """
Publish the Docker images. Source version: {version}  (from __version__ in api_logic_server_cli/api_logic_server.py)

  You type                                Pushes to                       When
  --------------------------------------  ------------------------------  -------------------------------------
  python3 docker/push_image.py beta       {to_beta:<32}To test it, in Codespaces (dev branch)
  python3 docker/push_image.py release    {to_release:<32}The beta passed
  python3 docker/push_image.py latest     {to_latest:<32}Everyone should have it, production too

  Add --dry-run to see the commands, and run none.

Published now
  beta     {x}:{version}:  {beta}
  release  {std}:{version}:    {release}
  latest   is {latest}

The thinking
  - You ship what you tested. Only beta builds (several minutes). release and latest give that same image another name.
  - latest is a separate step, because production systems may use it: they get it the next time they pull. It asks you to confirm.
  - A release is never replaced. To fix one, change __version__, and start again with beta.
  - The order: BLT, commit and push, beta, test, release. Then latest, when you are ready.
  - Needs Docker running, and docker login as a user who can push to apilogicserver.
  - BLT does not use this. It builds api_logic_server_local, for this machine only, to test the Dockerfile.
"""


def show(version: str):
    def say(found):
        return f"yes, pushed {found[0]}" if found else "not yet"
    print(HELP.format(version=version, x="api_logic_server_x", std="api_logic_server",
                      to_beta=f"api_logic_server_x:{version}", to_release=f"api_logic_server:{version}", to_latest="api_logic_server:latest", beta=say(tag_info(BETA, version)),
                      release=say(tag_info(RELEASE, version)), latest=version_of_latest(RELEASE)))


def beta(version: str):
    if tag_info(RELEASE, version):
        stop(f"{version} is already released. Change __version__ first")
    if git("status", "--porcelain"):
        stop("there are uncommitted changes here, and the image would include them. Commit first")
    run("docker", "buildx", "build", "--push", "-f", "docker/api_logic_server.Dockerfile", "--build-arg", f"VERSION={version}",
        "--platform", PLATFORMS, "-t", f"{BETA}:{version}", "-t", f"{BETA}:latest", ".")
    print(f"\nNext: test it in Codespaces (dev branch), then: python3 docker/push_image.py release")


def release(version: str):
    if not tag_info(BETA, version):
        stop(f"there is no beta {version} to release. Run beta, and test it")
    if tag_info(RELEASE, version):
        stop(f"{version} is already released")
    run("docker", "buildx", "imagetools", "create", "-t", f"{RELEASE}:{version}", f"{BETA}:{version}")
    print("\n:latest has not moved. When everyone should have this: python3 docker/push_image.py latest")


def latest(version: str):
    if not tag_info(RELEASE, version):
        stop(f"{version} is not released yet")
    print(f"\n:latest is now {version_of_latest(RELEASE)}. This makes it {version}, for everyone who uses :latest, production included.")
    if not DRY_RUN and input(f"Type {version} to go ahead: ").strip() != version:
        stop("not confirmed")
    run("docker", "buildx", "imagetools", "create", "-t", f"{RELEASE}:latest", f"{RELEASE}:{version}")


if __name__ == "__main__":
    steps = {"beta": beta, "release": release, "latest": latest}
    asked = [each for each in sys.argv[1:] if each != "--dry-run"]
    if len(asked) > 1 or asked and asked[0] not in steps:
        show(source_version())
        raise SystemExit(f"Not an option: {' '.join(asked)}")
    steps.get(asked[0], show)(source_version()) if asked else show(source_version())
