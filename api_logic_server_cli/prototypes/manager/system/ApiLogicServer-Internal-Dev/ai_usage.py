#!/usr/bin/env python3
"""
ai_usage.py - how long an AI task took, and the tokens it used, from the AI tool's own session record.

Used by "implement reqs" (project CE, STEP 7) to fill the Execution Metrics of ad-libs.md with measured values:
the AI cannot see its own token counts, so it must not estimate them; this reads them from the record the tool keeps.

Supported: Claude Code (session transcripts in ~/.claude/projects/<dir>/<session>.jsonl, one usage entry per API
response). Other assistants (Copilot, Cursor, ...): tokens are reported as "not available"; wall time still works.

Usage (from anywhere):
    python ai_usage.py --since 2026-11-29T18:20:00Z                 # since a UTC time (as `date -u +%Y-%m-%dT%H:%M:%SZ` prints)
    python ai_usage.py --since 2026-11-29T18:20:00Z --until 2026-11-29T20:35:00Z
    python ai_usage.py --since ... --transcript <file.jsonl>          # a given transcript, not the newest one

Prints markdown table rows to paste into the Execution Metrics table.

Active Time vs Wall Time: Wall Time includes time the AI spent waiting for the person. Active Time removes it:
  - an AskUserQuestion, from the question to the answer
  - the end of a turn, from the AI's last output to the person's next message
A long tool run (a download, a test run) stays active. A long wait for a tool *permission* prompt looks the same as a
slow tool in the record, so gaps over 5 minutes that end in a tool result are listed as "possible approval waits",
not removed. Without a transcript, only Wall Time can be given.
"""
import argparse
import datetime as dt
import json
from pathlib import Path


def parse_time(text: str) -> dt.datetime:
    return dt.datetime.fromisoformat(text.replace('Z', '+00:00')).astimezone(dt.timezone.utc)


def newest_transcript() -> Path | None:
    """ the Claude Code transcript written most recently: the current session's """
    root = Path.home() / '.claude' / 'projects'
    if not root.is_dir():
        return None
    files = list(root.glob('*/*.jsonl'))
    return max(files, key=lambda f: f.stat().st_mtime) if files else None


def usage(transcript: Path, since: dt.datetime, until: dt.datetime) -> dict:
    """ token totals for API responses in [since, until]; a response logged on several lines is counted once (by id) """
    by_id = {}
    for line in transcript.open(encoding='utf-8'):
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        message = entry.get('message')
        if not isinstance(message, dict) or not message.get('usage') or not entry.get('timestamp'):
            continue
        when = parse_time(entry['timestamp'])
        if since <= when <= until:
            by_id[message.get('id') or id(entry)] = message
    totals = {'responses': len(by_id), 'models': sorted({m.get('model') for m in by_id.values() if m.get('model')})}
    for m in by_id.values():
        for key, value in m['usage'].items():
            if isinstance(value, int):
                totals[key] = totals.get(key, 0) + value
    return totals


def user_wait(transcript: Path, since: dt.datetime, until: dt.datetime):
    """ seconds the AI waited for the person in [since, until], and long gaps that may be approval waits """
    events = []
    for line in transcript.open(encoding='utf-8'):
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if entry.get('type') not in ('user', 'assistant') or not entry.get('timestamp'):
            continue
        when = parse_time(entry['timestamp'])
        if not since <= when <= until:
            continue
        content = (entry.get('message') or {}).get('content')
        blocks = [] if isinstance(content, str) else [b for b in (content or []) if isinstance(b, dict)]
        if entry['type'] == 'user':
            kind = 'tool_result' if any(b.get('type') == 'tool_result' for b in blocks) else 'human'
        else:
            kind = 'ask' if any(b.get('type') == 'tool_use' and b.get('name') == 'AskUserQuestion' for b in blocks) else 'ai'
        events.append((when, kind))
    events.sort()
    waited, maybe = 0.0, []
    for (t1, k1), (t2, k2) in zip(events, events[1:]):
        gap = (t2 - t1).total_seconds()
        if k2 == 'human' or (k1 == 'ask' and k2 == 'tool_result'):
            waited += gap
        elif gap > 300:
            maybe.append((t1, round(gap / 60)))
    return waited, maybe


def fmt(n: int) -> str:
    return f"{n:,}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    parser.add_argument('--since', required=True, help='start, ISO UTC (e.g. 2026-11-29T18:20:00Z)')
    parser.add_argument('--until', help='end, ISO UTC (default: now)')
    parser.add_argument('--transcript', help='Claude Code transcript .jsonl (default: the newest one)')
    args = parser.parse_args()
    since = parse_time(args.since)
    until = parse_time(args.until) if args.until else dt.datetime.now(dt.timezone.utc)
    minutes = (until - since).total_seconds() / 60
    local = lambda t: t.astimezone().strftime('%Y-%m-%d %H:%M')

    print(f"| Started | {local(since)} |")
    print(f"| Ended | {local(until)} |")

    transcript = Path(args.transcript) if args.transcript else newest_transcript()
    if transcript is None or not transcript.is_file():
        print(f"| Wall Time | {minutes:.0f} min (includes any time waiting for the user; no record to remove it) |")
        print("| AI Tokens | not available (no Claude Code transcript; other assistants do not expose usage) |")
        return
    waited, maybe = user_wait(transcript, since, until)
    print(f"| Active Time | {minutes - waited / 60:.0f} min |")
    print(f"| User Wait | {waited / 60:.0f} min (questions and turn ends; wall time {minutes:.0f} min) |")
    if maybe:
        listed = ', '.join(f"{local(t)} ({m} min)" for t, m in maybe)
        print(f"| Possible Approval Waits | {listed}: counted as active; a long tool run, or a permission prompt left open |")
    t = usage(transcript, since, until)
    if not t['responses']:
        print(f"| AI Tokens | not available (no usage entries in {transcript.name} for this window) |")
        return
    fresh_in = t.get('input_tokens', 0) + t.get('cache_creation_input_tokens', 0)
    print(f"| Model | {', '.join(t['models'])} |")
    print(f"| AI Responses | {t['responses']} |")
    print(f"| Output Tokens | {fmt(t.get('output_tokens', 0))} |")
    print(f"| Input Tokens | {fmt(fresh_in)} new + {fmt(t.get('cache_read_input_tokens', 0))} from cache |")


if __name__ == '__main__':
    main()
