"""Copy the tools' phone pages into BookingToolbox/Web/, the folder the app carries inside it.

Each page is made in a repository of its own (book_restaurant, get_train_ticket, hsr_ticket)
and lives in that repository's docs/ folder. BookingToolbox/Tools.json says which repository
goes into which folder. This tool copies the files as they were last committed there, and
writes Web/SOURCES.json: the commit each copy came from and a checksum of every file.
tests/test_bundle.py fails when a copy was changed by hand or a file is missing.

    # The three repositories sit next to this one
    python tools/sync_web.py

    # ... or in another folder
    python tools/sync_web.py --repos D:/code

    # Only say whether the copies are the newest commits; change nothing
    python tools/sync_web.py --check
"""
import argparse
import fnmatch
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TOOLS = os.path.join(ROOT, "BookingToolbox", "Tools.json")
WEB = os.path.join(ROOT, "BookingToolbox", "Web")
SOURCES = os.path.join(WEB, "SOURCES.json")
# What a page needs to run. The pictures for the READMEs stay behind.
WANTED = ["*.html", "*.css", "*.js", "*.webmanifest", "icon.svg", "icon-*.png"]


def git(repo, *arguments):
    """Run git in a repository and return what it printed, as bytes."""
    return subprocess.run(["git", "-C", repo] + list(arguments), check=True, capture_output=True).stdout


def page_files(repo, commit):
    """The files of the page in docs/ at a commit: {name: content}."""
    listed = git(repo, "ls-tree", "--name-only", commit, "docs/").decode("utf-8").splitlines()
    names = sorted(name[len("docs/"):] for name in listed)
    wanted = [name for name in names if any(fnmatch.fnmatch(name, pattern) for pattern in WANTED)]
    return {name: git(repo, "show", "%s:docs/%s" % (commit, name)) for name in wanted}


def pages():
    """Folder inside Web/ -> the repository whose docs/ folder it is copied from, as Tools.json has it."""
    with open(TOOLS, encoding="utf-8") as file:
        return {tool["folder"]: tool["repository"] for tool in json.load(file)}


def newest(repos):
    """What Web/SOURCES.json should say now, and the content of every file."""
    record, contents = {}, {}
    for folder, name in pages().items():
        repo = os.path.join(repos, name)
        commit = git(repo, "rev-parse", "HEAD").decode("ascii").strip()
        files = page_files(repo, commit)
        contents[folder] = files
        record[folder] = {
            "repository": "https://github.com/Ga1ou/%s" % name,
            "commit": commit,
            "files": {each: hashlib.sha256(content).hexdigest() for each, content in files.items()},
        }
    return record, contents


def main():
    parser = argparse.ArgumentParser(description="Copy the tools' phone pages into BookingToolbox/Web/.")
    parser.add_argument("--repos", default=os.path.join(ROOT, ".."),
                        help="the folder that holds the three repositories (default: next to this one)")
    parser.add_argument("--check", action="store_true", help="only say whether the copies are current")
    asked = parser.parse_args()

    record, contents = newest(os.path.abspath(asked.repos))
    text = json.dumps(record, ensure_ascii=False, indent=2) + "\n"
    if asked.check:
        try:
            with open(SOURCES, encoding="utf-8") as file:
                current = file.read() == text
        except FileNotFoundError:
            current = False
        print("The copies in Web/ are current." if current
              else "The copies in Web/ are out of date. Run: python tools/sync_web.py")
        return 0 if current else 1

    shutil.rmtree(WEB, ignore_errors=True)   # so a file or a tool that was removed goes away here too
    for folder, files in contents.items():
        target = os.path.join(WEB, folder)
        os.makedirs(target)
        for name, content in files.items():
            with open(os.path.join(target, name), "wb") as file:
                file.write(content)
        print("%-10s %2d files from %s" % (folder, len(files), record[folder]["repository"]))
        print("%-10s    commit %s" % ("", record[folder]["commit"]))
    with open(SOURCES, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
