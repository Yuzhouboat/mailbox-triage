#!/usr/bin/env python3
"""Precheck for the "Mailbox triage" automation: close earlier runs' terminal tabs.

Always exits 0: any other exit code makes Orca skip the run.
"""
import json
import os
import re
import subprocess
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
TITLE = re.compile(r"Mailbox triage run \d+")


def orca(*args):
    cli = os.environ.get("ORCA_CLI_COMMAND") or str(
        Path.home() / ".cache/orca/appimage/launcher/orca-ide"
    )
    out = subprocess.run(
        [cli, *args, "--json"], capture_output=True, text=True, check=True, timeout=20
    ).stdout
    return json.loads(out)["result"]


def old_tabs():
    terminals = orca(
        "terminal", "list", "--worktree", f"path:{WORKSPACE}", "--limit", "200"
    )["terminals"]
    return [t for t in terminals if TITLE.fullmatch(t.get("title") or "")]


def main():
    for t in old_tabs():
        try:
            orca("terminal", "close", "--terminal", t["handle"], "--tab")
            print(f"closed {t['title']}")
        except Exception as e:
            print(f"could not close {t['title']}: {e}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"close-old-tabs failed: {e}")
