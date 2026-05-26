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

# Template-only scaffolding stripped from a generated library. These exist to
# develop/validate the template itself and are noise in a real project.
VERIFY_WORKFLOW = ".github/workflows/verify-customization.yml"
MAIN_WORKFLOW   = ".github/workflows/main.yml"

# The verify-customization job block in main.yml (removed wholesale, including
# the trailing blank line so the surrounding jobs stay separated by one line).
VERIFY_JOB_BLOCK = (
    "  verify-customization:\n"
    "    needs: build-image\n"
    "    uses: ./.github/workflows/verify-customization.yml\n\n"
)

# Replacement changelog for the freshly customized project.
FRESH_CHANGELOG = """\
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
"""

# Template-marketing prose rewritten to describe a real library instead of the
# template. Each OLD string is free of placeholder tokens, so it still matches
# verbatim after the substitution pass has run.
README_INTRO_OLD = (
    "A fully scaffolded C++ library template with CMake presets, static analysis, "
    "code coverage, unit testing, Doxygen documentation, and GitHub Actions CI/CD."
)
README_INTRO_NEW = (
    "A C++ library with CMake presets, static analysis, code coverage, unit "
    "testing, Doxygen documentation, and GitHub Actions CI/CD."
)

INDEX_META_OLD = (
    "A GitHub template repository that eliminates C++ library boilerplate — "
    "CMake, CI/CD, testing, coverage, and documentation pre-configured so you "
    "can start writing library code immediately."
)
INDEX_META_NEW = (
    "A C++ library with CMake, CI/CD, testing, coverage, and documentation."
)

INDEX_PROJECT_PAGE_OLD = (
    "<p>This template ships with a GitHub Pages landing page. Run "
    "<code>scripts/customize.py</code> once to personalize it, then every "
    "release automatically deploys your project page alongside the API docs.</p>"
)
INDEX_PROJECT_PAGE_NEW = (
    "<p>A GitHub Pages landing page deploys automatically alongside the API "
    "docs on every release.</p>"
)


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


def _remove_html_section(html: str, heading: str):
    marker = f"<h2>{heading}</h2>"
    hpos = html.find(marker)
    if hpos == -1:
        return html, False
    open_pos = html.rfind("<section>", 0, hpos)
    close_pos = html.find("</section>", hpos)
    if open_pos == -1 or close_pos == -1:
        return html, False
    start = html.rfind("\n", 0, open_pos) + 1   # include the section's indentation
    end = close_pos + len("</section>")
    while end < len(html) and html[end] == "\n":  # drop trailing blank line(s)
        end += 1
    return html[:start] + html[end:], True


def _replace_html_section_body(html: str, heading: str, inner: str):
    marker = f"<h2>{heading}</h2>"
    hpos = html.find(marker)
    if hpos == -1:
        return html, False
    body_start = hpos + len(marker)
    end = html.find("</section>", body_start)
    if end == -1:
        return html, False
    return html[:body_start] + inner + html[end:], True


def cleanup_template_artifacts(root: Path, pascal: str, dry_run: bool):
    # Remove the verify-customization workflow and its job in main.yml.
    workflow = root / VERIFY_WORKFLOW
    if workflow.exists():
        print(f"  remove: {VERIFY_WORKFLOW}")
        if not dry_run:
            workflow.unlink()

    main_yml = root / MAIN_WORKFLOW
    if main_yml.exists():
        text = main_yml.read_text(encoding="utf-8")
        if VERIFY_JOB_BLOCK in text:
            print(f"  edit:   {MAIN_WORKFLOW} (drop verify-customization job)")
            if not dry_run:
                main_yml.write_text(text.replace(VERIFY_JOB_BLOCK, ""), encoding="utf-8")

    # Drop the template-usage section from the README (matched by heading so it
    # is robust to the placeholder substitutions already applied above), and
    # rewrite the template-marketing intro to describe a plain library.
    readme = root / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        start = text.find("## Using This Template")
        nxt = text.find("\n## ", start + 1) if start != -1 else -1
        if start != -1 and nxt != -1:
            print("  edit:   README.md (drop 'Using This Template' section)")
            text = text[:start] + text[nxt + 1:]
        if README_INTRO_OLD in text:
            print("  edit:   README.md (rewrite intro line)")
            text = text.replace(README_INTRO_OLD, README_INTRO_NEW)
        text = text.replace(
            "This template uses [cmake-library-support]",
            "This project uses [cmake-library-support]",
        )
        if not dry_run:
            readme.write_text(text, encoding="utf-8")

    # Reset the changelog so the new project starts from a clean history.
    changelog = root / "CHANGELOG.md"
    if changelog.exists():
        print("  reset:  CHANGELOG.md")
        if not dry_run:
            changelog.write_text(FRESH_CHANGELOG, encoding="utf-8")

    # De-templatize the GitHub Pages landing page: rewrite the marketing prose,
    # drop the template Quick Start instructions, and turn the hero into a
    # placeholder describing the new library.
    index_html = root / "index.html"
    if index_html.exists():
        html = index_html.read_text(encoding="utf-8")
        about = (
            f"\n      <p>\n"
            f"        {pascal} is a C++ library with cross-platform CMake presets, "
            f"clang-tidy static analysis, enforced code coverage, unit testing, and "
            f"automated API documentation already configured. Replace this section "
            f"with a description of what the library does and why someone would use "
            f"it.\n      </p>\n    "
        )
        html, did_about = _replace_html_section_body(html, "What is this?", about)
        html, did_quick = _remove_html_section(html, "Quick Start")
        replaced = []
        for old, new in (
            (INDEX_META_OLD, INDEX_META_NEW),
            ("<h2>What you get</h2>", "<h2>Features</h2>"),
            (INDEX_PROJECT_PAGE_OLD, INDEX_PROJECT_PAGE_NEW),
        ):
            if old in html:
                html = html.replace(old, new)
                replaced.append(True)
        if did_about or did_quick or replaced:
            print("  edit:   index.html (rewrite landing-page prose)")
            if not dry_run:
                index_html.write_text(html, encoding="utf-8")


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

    print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Removing template-only artifacts...")
    cleanup_template_artifacts(root, pascal, args.dry_run)

    print("\n⚠  Remember to replace assets/donut-engineer-icon.png with your own icon.")
    print("Done.\n")


if __name__ == "__main__":
    main()
