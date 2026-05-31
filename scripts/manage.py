#!/usr/bin/env python3
"""Utility script for managing C++ library template projects.

Commands:
  init          Rename placeholder names to your library name (run once after cloning)
  add-library   Scaffold a new library under libs/ and wire it into CMake
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from collections import namedtuple
from pathlib import Path

# ---------------------------------------------------------------------------
# Name derivation
# ---------------------------------------------------------------------------

Names = namedtuple("Names", ["camel", "pascal", "kebab", "upper"])

_PLACEHOLDER = Names(
    camel="myLibrary",
    pascal="MyLibrary",
    kebab="my-library",
    upper="MY_LIBRARY",
)

_SKIP_DIRS = {".git", "build", "install", ".claude"}


def _split_words(raw: str) -> list[str]:
    """Split any naming convention into a list of lowercase words."""
    # kebab-case or snake_case
    if "-" in raw or "_" in raw:
        return [w.lower() for w in re.split(r"[-_]+", raw) if w]
    # ALLCAPS → treat as single word
    if raw.isupper():
        return [raw.lower()]
    # camelCase / PascalCase — split on uppercase transitions
    words = re.sub(r"([A-Z])", r" \1", raw).split()
    return [w.lower() for w in words if w]


def derive_names(raw: str) -> Names:
    """Convert any naming convention to all four template variants."""
    words = _split_words(raw)
    camel = words[0] + "".join(w.capitalize() for w in words[1:])
    pascal = "".join(w.capitalize() for w in words)
    kebab = "-".join(words)
    upper = "_".join(w.upper() for w in words)
    return Names(camel=camel, pascal=pascal, kebab=kebab, upper=upper)


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

def _is_text_file(path: Path) -> bool:
    try:
        path.read_bytes()[:512].decode("utf-8")
        return True
    except (UnicodeDecodeError, OSError):
        return False


def _collect_text_files(root: Path) -> list[Path]:
    files = []
    for path in root.rglob("*"):
        if path.is_file() and not any(p in _SKIP_DIRS for p in path.parts):
            if _is_text_file(path):
                files.append(path)
    return files


def _make_substitution_map(src: Names, dst: Names) -> list[tuple[str, str]]:
    # Order matters: longer/more-specific patterns first to avoid partial replacements
    return [
        (src.upper, dst.upper),
        (src.pascal, dst.pascal),
        (src.kebab, dst.kebab),
        (src.camel, dst.camel),
    ]


def _replace_in_file(path: Path, mapping: list[tuple[str, str]]) -> bool:
    original = path.read_text(encoding="utf-8")
    result = original
    for old, new in mapping:
        result = result.replace(old, new)
    if result != original:
        path.write_text(result, encoding="utf-8")
        return True
    return False


# ---------------------------------------------------------------------------
# init command
# ---------------------------------------------------------------------------

def init_command(
    root: Path,
    name: str,
    version: str = "1.0.0",
    dry_run: bool = False,
) -> list[str]:
    """Rename all placeholder names to the user's library name.

    Returns a list of human-readable change descriptions.
    """
    dst = derive_names(name)
    src = _PLACEHOLDER

    if dst == src:
        raise ValueError(
            f"'{name}' resolves to the placeholder name — choose a different name."
        )

    # Guard: detect if already initialized (placeholder library dir must exist)
    placeholder_lib_dir = root / "libs" / src.camel
    if not placeholder_lib_dir.is_dir():
        raise RuntimeError(
            f"Template already initialized: libs/{src.camel} not found. "
            "Run init only once on a fresh clone."
        )

    if dry_run:
        _print_dry_run(root, src, dst, version)
        return []

    changes: list[str] = []
    mapping = _make_substitution_map(src, dst)

    # 1. Replace content in all text files first (before renaming)
    for fpath in _collect_text_files(root):
        if _replace_in_file(fpath, mapping):
            changes.append(f"updated content: {fpath.relative_to(root)}")

    # 2. Update version in library CMakeLists.txt
    lib_cmake = root / "libs" / src.camel / "CMakeLists.txt"
    if lib_cmake.is_file():
        text = lib_cmake.read_text(encoding="utf-8")
        updated = re.sub(r"VERSION\s+\d+\.\d+\.\d+", f"VERSION {version}", text, count=1)
        if updated != text:
            lib_cmake.write_text(updated, encoding="utf-8")
            changes.append(f"updated version to {version}")

    # 3. Rename files inside the library directory (deepest first)
    lib_dir = root / "libs" / src.camel
    _rename_files_in_dir(lib_dir, src, dst, root, changes)

    # 4. Rename the include subdirectory
    old_inc_dir = lib_dir / "include" / src.camel
    new_inc_dir = lib_dir / "include" / dst.camel
    if old_inc_dir.is_dir():
        old_inc_dir.rename(new_inc_dir)
        changes.append(f"renamed dir: {old_inc_dir.relative_to(root)} → {new_inc_dir.relative_to(root)}")

    # 5. Rename the library root directory last
    new_lib_dir = root / "libs" / dst.camel
    lib_dir.rename(new_lib_dir)
    changes.append(f"renamed dir: libs/{src.camel} → libs/{dst.camel}")

    return changes


def _rename_files_in_dir(
    directory: Path,
    src: Names,
    dst: Names,
    root: Path,
    changes: list[str],
) -> None:
    """Rename files within directory whose names contain placeholder strings."""
    for path in list(directory.rglob("*")):
        if not path.is_file():
            continue
        old_name = path.name
        new_name = old_name
        for old, new in _make_substitution_map(src, dst):
            new_name = new_name.replace(old, new)
        if new_name != old_name:
            new_path = path.parent / new_name
            path.rename(new_path)
            changes.append(f"renamed file: {path.relative_to(root)} → {new_path.relative_to(root)}")


def _print_dry_run(root: Path, src: Names, dst: Names, version: str) -> None:
    print("[dry-run] The following changes would be made:")
    print(f"  library dir:  libs/{src.camel}  →  libs/{dst.camel}")
    print(f"  include dir:  include/{src.camel}  →  include/{dst.camel}")
    print(f"  source file:  src/{src.camel}.cpp  →  src/{dst.camel}.cpp")
    print(f"  header file:  {src.camel}.hpp  →  {dst.camel}.hpp")
    print(f"  test file:    test{src.pascal}.cpp  →  test{dst.pascal}.cpp")
    print(f"  version:      1.0.1  →  {version}")
    print(f"  find/replace: '{src.camel}' → '{dst.camel}' (and 3 other variants)")


# ---------------------------------------------------------------------------
# add-library command
# ---------------------------------------------------------------------------

_HEADER_TEMPLATE = """\
#pragma once

namespace {camel} {{

/// @brief Placeholder class — replace with your library's public API.
class {pascal} {{
public:
    {pascal}() = default;
    virtual ~{pascal}() = default;

    {pascal}(const {pascal}&) = default;
    {pascal}& operator=(const {pascal}&) = default;
    {pascal}({pascal}&&) = default;
    {pascal}& operator=({pascal}&&) = default;
}};

}} // namespace {camel}
"""

_VERSION_HPP_IN_TEMPLATE = """\
#pragma once

#define {upper}_VERSION_MAJOR @VERSION_MAJOR@
#define {upper}_VERSION_MINOR @VERSION_MINOR@
#define {upper}_VERSION_PATCH @VERSION_PATCH@

// Base version: major.minor.patch
#define {upper}_VERSION "@VERSION@"

// Full version: major.minor.patch on release branch, otherwise major.minor.patch-<commit-id>[-dirty]
#define {upper}_VERSION_FULL "@VERSION_FULL@"
"""

_SOURCE_TEMPLATE = """\
#include "{camel}/{camel}.hpp"

// This file exists so the static and shared targets have at least one
// translation unit. Remove or replace it as your library grows.

// Ensure the header is used so clang-tidy's misc-include-cleaner is satisfied.
// NOLINTNEXTLINE(bugprone-sizeof-expression)
static_assert(sizeof({camel}::{pascal}) > 0);
"""

_TEST_TEMPLATE = """\
#include "{camel}/{camel}.hpp"

#include <gtest/gtest.h>

namespace {camel} {{

// Replace this placeholder test with real unit tests for your library.
TEST({pascal}Test, Placeholder) {{ // NOLINT
    const {pascal} LIB;
    SUCCEED();
}}

}} // namespace {camel}
"""

_EXAMPLE_TEMPLATE = """\
#include "{camel}/{camel}.hpp"

// Replace this placeholder with a real usage example of your library.
auto main() -> int {{
    const {camel}::{pascal} LIB;
    (void)LIB;
    return 0;
}}
"""

_LIB_CMAKE_TEMPLATE = """\
project({camel}
    VERSION {version}
    LANGUAGES CXX
)

# Version header generation (runs at build time, not configure time)
add_custom_target({camel}_generate_version ALL
    COMMAND ${{CMAKE_COMMAND}}
        -D SOURCE_DIR=${{CMAKE_CURRENT_SOURCE_DIR}}
        -D VERSION=${{PROJECT_VERSION}}
        -D VERSION_MAJOR=${{PROJECT_VERSION_MAJOR}}
        -D VERSION_MINOR=${{PROJECT_VERSION_MINOR}}
        -D VERSION_PATCH=${{PROJECT_VERSION_PATCH}}
        -D TEMPLATE=${{CMAKE_CURRENT_SOURCE_DIR}}/include/{camel}/version.hpp.in
        -D OUTPUT=${{CMAKE_CURRENT_SOURCE_DIR}}/include/{camel}/version.hpp
        -P ${{CMAKE_LIBRARY_SUPPORT_DIR}}/generate-version.cmake
    COMMENT "Generating {camel} version header"
)

# Library Building
add_subdirectory(src)

# Testing
if(BUILD_TESTING)
    add_subdirectory(tests)
endif()

# Examples
if(BUILD_EXAMPLES)
    add_subdirectory(examples)
endif()

find_package(Doxygen)

# Documentation
if(BUILD_DOCS AND DOXYGEN_FOUND)
    set(DOXYGEN_PROJECT_NAME "${{PROJECT_NAME}}")
    set(DOXYGEN_PROJECT_NUMBER "${{PROJECT_VERSION}}")
    set(DOXYGEN_OUTPUT_DIRECTORY "${{CMAKE_CURRENT_BINARY_DIR}}/docs")
    set(DOXYGEN_GENERATE_HTML YES)
    set(DOXYGEN_GENERATE_LATEX NO)
    set(DOXYGEN_USE_MDFILE_AS_MAINPAGE "${{CMAKE_CURRENT_SOURCE_DIR}}/README.md")
    set(DOXYGEN_GENERATE_TREEVIEW YES)
    set(DOXYGEN_DISABLE_INDEX NO)
    set(DOXYGEN_FULL_SIDEBAR NO)
    set(DOXYGEN_SEARCHENGINE NO)

    doxygen_add_docs({camel}Docs
        "${{CMAKE_CURRENT_SOURCE_DIR}}/README.md"
        "${{CMAKE_CURRENT_SOURCE_DIR}}/docs"
        "${{CMAKE_CURRENT_SOURCE_DIR}}/include"
        COMMENT "Generating API documentation"
    )
endif()

include(config-template)
generate_config_template(PACKAGE_NAME "{kebab}")

include(install-rules)
library_install_rules(
    PACKAGE_NAME "{kebab}"
    NAMESPACE "{kebab}"
    STATIC_TARGET {camel}
    SHARED_TARGET {camel}Shared
    INTERFACE_TARGET {camel}Interface
)

include(package-rules)
string(TOLOWER "${{CMAKE_CXX_COMPILER_ID}}" _compiler_tag)
library_package_rules(
    PACKAGE_NAME "{kebab}-${{_compiler_tag}}"
    DESCRIPTION "{pascal} C++ Library"
)
"""

_SRC_CMAKE_TEMPLATE = """\
# Static library
if(ENABLE_COVERAGE)
    include(coverage)
endif()

if(ENABLE_ASAN OR ENABLE_TSAN)
    include(sanitizers)
endif()

set(sources {camel}.cpp)

add_library({camel} STATIC ${{sources}})
set_target_properties({camel} PROPERTIES OUTPUT_NAME {camel})
target_include_directories({camel}
    PUBLIC
        $<BUILD_INTERFACE:${{PROJECT_SOURCE_DIR}}/include>
        $<BUILD_INTERFACE:${{CMAKE_BINARY_DIR}}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies({camel} {camel}_generate_version)
if(ENABLE_COVERAGE)
    target_enable_coverage(TARGET {camel})
endif()

if(ENABLE_ASAN)
    target_enable_sanitizers(TARGET {camel} ADDRESS UNDEFINED)
elseif(ENABLE_TSAN)
    target_enable_sanitizers(TARGET {camel} THREAD UNDEFINED)
endif()

# Shared library
add_library({camel}Shared SHARED ${{sources}})
set_target_properties({camel}Shared PROPERTIES
    OUTPUT_NAME  {camel}Shared
    VERSION      ${{PROJECT_VERSION}}
    SOVERSION    ${{PROJECT_VERSION_MAJOR}}
)
target_include_directories({camel}Shared
    PUBLIC
        $<BUILD_INTERFACE:${{PROJECT_SOURCE_DIR}}/include>
        $<BUILD_INTERFACE:${{CMAKE_BINARY_DIR}}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies({camel}Shared {camel}_generate_version)

# Interface (header-only) library
add_library({camel}Interface INTERFACE)
target_include_directories({camel}Interface
    INTERFACE
        $<BUILD_INTERFACE:${{PROJECT_SOURCE_DIR}}/include>
        $<BUILD_INTERFACE:${{CMAKE_BINARY_DIR}}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies({camel}Interface {camel}_generate_version)
"""

_TESTS_CMAKE_TEMPLATE = """\
include(FetchContent)

FetchContent_Declare(
    googletest
    GIT_REPOSITORY https://github.com/google/googletest.git
    GIT_TAG        v1.15.2
)

set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)

FetchContent_MakeAvailable(googletest)

if(ENABLE_COVERAGE)
    include(coverage)
endif()

if(ENABLE_ASAN OR ENABLE_TSAN)
    include(sanitizers)
endif()

set_target_properties(gtest gtest_main gmock gmock_main PROPERTIES
    CXX_CLANG_TIDY ""
    SYSTEM TRUE
)

add_executable({camel}Tests test{pascal}.cpp)

target_compile_options({camel}Tests PRIVATE -Werror)

target_link_libraries({camel}Tests
    PRIVATE
        {camel}
        GTest::gtest_main
)

include(GoogleTest)
gtest_add_tests(TARGET {camel}Tests)

if(ENABLE_COVERAGE)
    target_enable_coverage(TARGET {camel}Tests)
    add_coverage_report_target(TEST_TARGET {camel}Tests)
endif()

if(ENABLE_ASAN)
    target_enable_sanitizers(TARGET {camel}Tests ADDRESS UNDEFINED)
elseif(ENABLE_TSAN)
    target_enable_sanitizers(TARGET {camel}Tests THREAD UNDEFINED)
endif()
"""

_EXAMPLES_CMAKE_TEMPLATE = """\
add_executable(example example.cpp)

target_link_libraries(example
    PRIVATE
        {camel}
)
"""


def add_library_command(
    root: Path,
    name: str,
    version: str = "1.0.0",
) -> list[str]:
    """Scaffold a new library under libs/ and register it in the root CMakeLists.txt.

    Returns a list of created/modified file paths.
    """
    dst = derive_names(name)

    if dst.camel == _PLACEHOLDER.camel:
        raise ValueError(
            f"'{name}' is the placeholder name. "
            "Run 'init' first to rename the placeholder, then 'add-library' to add new ones."
        )

    lib_dir = root / "libs" / dst.camel
    if lib_dir.exists():
        raise RuntimeError(
            f"libs/{dst.camel} already exists. "
            "Choose a different library name."
        )

    created: list[str] = []

    def _write(rel: str, content: str) -> None:
        path = lib_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        created.append(str(path.relative_to(root)))

    ctx = dict(camel=dst.camel, pascal=dst.pascal, kebab=dst.kebab, upper=dst.upper, version=version)

    _write("CMakeLists.txt", _LIB_CMAKE_TEMPLATE.format(**ctx))
    _write(f"include/{dst.camel}/{dst.camel}.hpp", _HEADER_TEMPLATE.format(**ctx))
    _write(f"include/{dst.camel}/version.hpp.in", _VERSION_HPP_IN_TEMPLATE.format(**ctx))
    _write(f"src/{dst.camel}.cpp", _SOURCE_TEMPLATE.format(**ctx))
    _write("src/CMakeLists.txt", _SRC_CMAKE_TEMPLATE.format(**ctx))
    _write(f"tests/test{dst.pascal}.cpp", _TEST_TEMPLATE.format(**ctx))
    _write("tests/CMakeLists.txt", _TESTS_CMAKE_TEMPLATE.format(**ctx))
    _write("examples/example.cpp", _EXAMPLE_TEMPLATE.format(**ctx))
    _write("examples/CMakeLists.txt", _EXAMPLES_CMAKE_TEMPLATE.format(**ctx))
    _write("docs/.gitkeep", "")

    # Register new library in root CMakeLists.txt
    root_cmake = root / "CMakeLists.txt"
    cmake_text = root_cmake.read_text(encoding="utf-8")
    new_line = f"add_subdirectory(libs/{dst.camel})\n"
    if new_line not in cmake_text:
        cmake_text += new_line
        root_cmake.write_text(cmake_text, encoding="utf-8")
        created.append("CMakeLists.txt (updated)")

    return created


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage C++ library template projects.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Rename placeholder names (run once after cloning)")
    p_init.add_argument("--name", required=True, help="Your library name (e.g. myAwesomeLib)")
    p_init.add_argument("--version", default="1.0.0", help="Initial version (default: 1.0.0)")
    p_init.add_argument("--dry-run", action="store_true", help="Preview changes without applying")

    p_add = sub.add_parser("add-library", help="Scaffold a new library under libs/")
    p_add.add_argument("--name", required=True, help="New library name (e.g. myNewLib)")
    p_add.add_argument("--version", default="1.0.0", help="Initial version (default: 1.0.0)")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    root = Path.cwd()

    if args.command == "init":
        changes = init_command(root, args.name, args.version, args.dry_run)
        if not args.dry_run:
            print(f"Initialized library '{args.name}'. {len(changes)} changes made.")
            for c in changes:
                print(f"  {c}")
    elif args.command == "add-library":
        created = add_library_command(root, args.name, args.version)
        print(f"Created library '{args.name}'. {len(created)} files created/updated.")
        for c in created:
            print(f"  {c}")

    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
