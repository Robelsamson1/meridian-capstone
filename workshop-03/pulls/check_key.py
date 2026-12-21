"""Check that the Census API key is not in anything Git holds or would commit.

Searches for the exact value of CENSUS_API_KEY in:
- every tracked file, and every untracked file Git does not ignore
- every object in the local Git history (files, commit messages, tags)
Prints file names and commit IDs only, never the key.
Exits 0 if the key is not found, 1 if it is found or the check fails.
Run: .venv/Scripts/python workshop-03/pulls/check_key.py
"""
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def git(*args):
    """Run a read-only Git command at the repo root and return its raw output."""
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    if done.returncode != 0:
        sys.exit(f"git {args[0]} failed with exit code {done.returncode}")
    return done.stdout


def show(path):
    """A printable file name, with the key hidden if the name contains it."""
    return ascii(os.fsdecode(path.replace(needle, b"[KEY]")))


def objects():
    """Yield (id, type, content) for every object in the local repository."""
    command = ["git", "cat-file", "--batch-all-objects", "--batch"]
    with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE) as process:
        while header := process.stdout.readline():
            object_id, kind, size = header.decode().split()
            content = process.stdout.read(int(size))
            process.stdout.read(1)  # newline after each object
            yield object_id, kind, content
    if process.returncode != 0:
        sys.exit("git cat-file failed")


load_dotenv(ROOT / ".env")
key = (os.getenv("CENSUS_API_KEY") or "").strip()
if not key:
    sys.exit("CENSUS_API_KEY is not set in .env")
needle = key.encode()

# Files Git would commit: tracked, plus untracked and not ignored.
listed = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
paths = sorted({p for p in listed.split(b"\0") if p})
file_hits, searched = [], 0
for path in paths:
    full = ROOT / os.fsdecode(path)
    if not full.is_file():
        print(f"Not on disk, so not searched as a file: {show(path)}")
        continue
    searched += 1
    if needle in path or needle in full.read_bytes():
        file_hits.append(path)

# History: search every object, then trace any hit back to its commits.
object_hits, object_count = {}, 0
for object_id, kind, content in objects():
    object_count += 1
    if needle in content:
        object_hits[object_id] = kind

commits = git("rev-list", "--all", "--reflog").decode().split()
history_hits, traced = [], set()
if object_hits:
    for commit in commits:
        if commit in object_hits:
            history_hits.append(f"{commit} (commit message or details)")
            traced.add(commit)
        for entry in git("ls-tree", "-r", "-t", "-z", commit).split(b"\0"):
            if not entry:
                continue
            info, path = entry.split(b"\t", 1)
            object_id = info.split()[2].decode()
            if object_id in object_hits:
                history_hits.append(f"{commit} {show(path)}")
                traced.add(object_id)
    for object_id in object_hits.keys() - traced:
        history_hits.append(
            f"{object_hits[object_id]} {object_id} (not traced to a file in a commit)"
        )

print(f"Files Git would commit: searched {searched}, key found in {len(file_hits)}")
for path in file_hits:
    print(f"  {show(path)}")
print(
    f"Git history: searched {len(commits)} commits ({object_count} objects), "
    f"key found in {len(history_hits)} places"
)
for hit in history_hits:
    print(f"  {hit}")
sys.exit(1 if file_hits or history_hits else 0)
