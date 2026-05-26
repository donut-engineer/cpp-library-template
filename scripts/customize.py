#!/usr/bin/env python3
"""Customize cpp-library-template for your project.

Usage:
    python3 scripts/customize.py --name myAwesomeLib --username alice --tagline "Your tagline."

Optional:
    --repo-name my-custom-repo   Override the GitHub repo name (defaults to kebab form of --name)
    --dry-run                    Print what would change without modifying any files
    --yes, -y                    Skip the confirmation prompt (for non-interactive use)
"""

import argparse
import os
import re
import sys
from pathlib import Path

SKIP_DIRS  = {".git", "build", "_build", "install", "__pycache__", ".claude", "scripts"}
SKIP_FILES = {".git"}
PLACEHOLDER_CAMEL   = "myLibrary"
PLACEHOLDER_KEBAB   = "my-library"
PLACEHOLDER_PASCAL  = "MyLibrary"
PLACEHOLDER_UPPER   = "MY_LIBRARY_"
PLACEHOLDER_REPO    = "cpp-library-template"
PLACEHOLDER_USER    = "donut-engineer"
PLACEHOLDER_TAGLINE = "Turn days of setup into hours."

# Upstream references that happen to contain a placeholder (the template
# author's username) but point at a real external dependency, not the user's
# own repo. These are masked before substitution and restored afterwards so the
# generic username replacement leaves them untouched.
PROTECTED = [
    "donut-engineer/cmake-library-support",
]

RENAMES = [
    # (old relative path pattern, new name template)
    # The header rename must precede the directory rename so the file is moved
    # while include/myLibrary still exists; it then travels with the renamed dir.
    ("MyLibraryDevContainer",            "{pascal}DevContainer"),
    ("include/myLibrary/myLibrary.hpp",  "include/myLibrary/{camel}.hpp"),
    ("include/myLibrary",                "include/{camel}"),
    ("src/myLibrary.cpp",                "src/{camel}.cpp"),
    ("tests/testMyLibrary.cpp",          "tests/test{pascal}.cpp"),
]


def to_kebab(camel: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", camel).lower()


def to_pascal(camel: str) -> str:
    return camel[0].upper() + camel[1:]


def to_upper(kebab: str) -> str:
    return kebab.replace("-", "_").upper() + "_"


def validate_camel(name: str) -> None:
    if not re.match(r"^[a-z][a-zA-Z0-9]*$", name):
        print(f"Error: --name must be camelCase (e.g. myAwesomeLib), got: {name!r}")
        sys.exit(1)


def is_binary(path: Path) -> bool:
    try:
        path.read_text(encoding="utf-8")
        return False
    except (UnicodeDecodeError, PermissionError):
        return True


def build_substitutions(camel, kebab, pascal, upper, repo, username, tagline):
    # Order matters — longest/most specific first to avoid partial replacements
    subs = [
        (PLACEHOLDER_UPPER,   upper),
        (PLACEHOLDER_PASCAL,  pascal),
        (PLACEHOLDER_CAMEL,   camel),
        (PLACEHOLDER_KEBAB,   kebab),
        (PLACEHOLDER_REPO,    repo),
        (PLACEHOLDER_USER,    username),
    ]
    if tagline:
        subs.append((PLACEHOLDER_TAGLINE, tagline))
    return subs


def process_file(path: Path, subs: list, dry_run: bool) -> bool:
    if is_binary(path):
        return False
    original = path.read_text(encoding="utf-8")
    updated = original
    for i, token in enumerate(PROTECTED):
        updated = updated.replace(token, f"\x00PROTECTED{i}\x00")
    for old, new in subs:
        updated = updated.replace(old, new)
    for i, token in enumerate(PROTECTED):
        updated = updated.replace(f"\x00PROTECTED{i}\x00", token)
    if updated != original:
        if not dry_run:
            path.write_text(updated, encoding="utf-8")
        return True
    return False


def walk_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for filename in filenames:
            if filename not in SKIP_FILES:
                yield Path(dirpath) / filename


def do_renames(root: Path, camel, kebab, pascal, dry_run: bool):
    fmt = {"camel": camel, "kebab": kebab, "pascal": pascal}
    for old_pattern, new_template in RENAMES:
        old_path = root / old_pattern
        if old_path.exists():
            new_name = new_template.format(**fmt)
            new_path = root / new_name
            print(f"  rename: {old_pattern} → {new_name}")
            if not dry_run:
                old_path.rename(new_path)


def main():
    parser = argparse.ArgumentParser(description="Customize cpp-library-template")
    parser.add_argument("--name",      required=True, help="Library name in camelCase (e.g. myAwesomeLib)")
    parser.add_argument("--username",  required=True, help="Your GitHub username")
    parser.add_argument("--tagline",   default="",    help="Landing page tagline (optional)")
    parser.add_argument("--repo-name", default="",    help="GitHub repo name if different from kebab library name")
    parser.add_argument("--dry-run",   action="store_true", help="Show changes without writing files")
    parser.add_argument("--yes", "-y", action="store_true", help="Skip the confirmation prompt (non-interactive)")
    args = parser.parse_args()

    validate_camel(args.name)

    camel  = args.name
    kebab  = to_kebab(camel)
    pascal = to_pascal(camel)
    upper  = to_upper(kebab)
    repo   = args.repo_name if args.repo_name else kebab

    subs = build_substitutions(camel, kebab, pascal, upper, repo, args.username, args.tagline)

    print("\nSubstitution plan:")
    print(f"  {'Placeholder':<30} {'Replacement'}")
    print(f"  {'-'*30} {'-'*30}")
    for old, new in subs:
        print(f"  {old:<30} {new}")

    if not args.dry_run and not args.yes:
        answer = input("\nProceed? [y/N] ").strip().lower()
        if answer != "y":
            print("Aborted.")
            sys.exit(0)

    root = Path(__file__).parent.parent

    print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Processing files...")
    changed = []
    for filepath in walk_files(root):
        if process_file(filepath, subs, args.dry_run):
            changed.append(filepath.relative_to(root))

    if changed:
        print(f"\n  Modified {len(changed)} file(s):")
        for f in changed:
            print(f"    {f}")
    else:
        print("  No files needed changes.")

    print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Renaming files and directories...")
    do_renames(root, camel, kebab, pascal, args.dry_run)

    print("\n⚠  Remember to replace assets/donut-engineer-icon.png with your own icon.")
    print("Done.\n")


if __name__ == "__main__":
    main()
