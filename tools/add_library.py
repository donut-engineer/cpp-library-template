#!/usr/bin/env python3
"""Scaffold a new C++ library into the monorepo under ``libs/<name>/``.

The repo ships this generator instead of a checked-in stub library. Run it once
per library you want; it is safe to run repeatedly (it refuses to overwrite an
existing library and de-duplicates its entry in the root CMakeLists.txt).

    python tools/add_library.py mathUtils --description "Math Utilities C++ Library"

A library name may be given in any casing (myLibrary, MyLibrary, my-library,
MY_LIBRARY); the four canonical forms are derived from it.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import string
import sys
from dataclasses import dataclass
from pathlib import Path

BEGIN_MARKER = "# === BEGIN GENERATED LIBRARY LIST (managed by tools/add_library.py) ==="
END_MARKER = "# === END GENERATED LIBRARY LIST ==="

_VALID_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9]*([-_][A-Za-z0-9]+)*$")
_SUBDIR_RE = re.compile(r"^\s*add_subdirectory\(libs/([A-Za-z0-9_-]+)\)\s*$")


# --------------------------------------------------------------------------
# Name derivation
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class NameForms:
    words: list[str]
    camel: str
    pascal: str
    kebab: str
    upper: str


def split_words(name: str) -> list[str]:
    s = re.sub(r"[-_\s]+", " ", name.strip())
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", s)        # camelCase boundary
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", s)     # ACRONYMWord boundary
    return [w.lower() for w in s.split()]


def to_camel(words: list[str]) -> str:
    return words[0] + "".join(w.capitalize() for w in words[1:])


def to_pascal(words: list[str]) -> str:
    return "".join(w.capitalize() for w in words)


def to_kebab(words: list[str]) -> str:
    return "-".join(words)


def to_upper(words: list[str]) -> str:
    return "_".join(w.upper() for w in words) + "_"


def validate_name(name: str) -> None:
    if not name or not name.strip():
        raise ValueError("library name must not be empty")
    if not _VALID_NAME.match(name):
        raise ValueError(
            f"invalid library name {name!r}: use letters and digits with single "
            "'-' or '_' separators, starting with a letter"
        )


def derive_names(name: str) -> NameForms:
    validate_name(name)
    words = split_words(name)
    return NameForms(
        words=words,
        camel=to_camel(words),
        pascal=to_pascal(words),
        kebab=to_kebab(words),
        upper=to_upper(words),
    )


# --------------------------------------------------------------------------
# Templates
# --------------------------------------------------------------------------
# C++ / version templates use the default ``$`` delimiter (none of these files
# contain a literal ``$``). The CMake template uses ``@`` as the delimiter so the
# many literal ``${...}`` and ``$<...>`` CMake expressions need no escaping (the
# template text contains no literal ``@``).

class _CMakeTemplate(string.Template):
    delimiter = "@"


_HEADER = string.Template(
    """#pragma once

namespace ${camel} {

/// @brief Placeholder class — replace with your library's public API.
class ${pascal} {
public:
    ${pascal}() = default;
    virtual ~${pascal}() = default;

    ${pascal}(const ${pascal}&) = default;
    ${pascal}& operator=(const ${pascal}&) = default;
    ${pascal}(${pascal}&&) = default;
    ${pascal}& operator=(${pascal}&&) = default;
};

} // namespace ${camel}
"""
)

_VERSION_IN = string.Template(
    """#pragma once

#define ${upper}VERSION_MAJOR @VERSION_MAJOR@
#define ${upper}VERSION_MINOR @VERSION_MINOR@
#define ${upper}VERSION_PATCH @VERSION_PATCH@

// Base version: major.minor.patch
#define ${upper}VERSION "@VERSION@"

// Full version: major.minor.patch on release branch, otherwise
// major.minor.patch-<commit-id>[-dirty]
#define ${upper}VERSION_FULL "@VERSION_FULL@"
"""
)

_SOURCE = string.Template(
    """#include "${camel}/${camel}.hpp"

// This file exists so the static and shared targets have at least one
// translation unit. Remove or replace it as your library grows.

// Ensure the header is used so clang-tidy's misc-include-cleaner is satisfied.
// NOLINTNEXTLINE(bugprone-sizeof-expression)
static_assert(sizeof(${camel}::${pascal}) > 0);
"""
)

_TEST = string.Template(
    """#include "${camel}/${camel}.hpp"

#include <gtest/gtest.h>

namespace ${camel} {

// Replace this placeholder test with real unit tests for your library.
TEST(${pascal}Test, Placeholder) { // NOLINT
    const ${pascal} LIB;
    SUCCEED();
}

} // namespace ${camel}
"""
)

_EXAMPLE = string.Template(
    """#include "${camel}/${camel}.hpp"

// Replace this placeholder with a real usage example of your library.
auto main() -> int {
    const ${camel}::${pascal} LIB;
    (void)LIB;
    return 0;
}
"""
)

_CMAKE = _CMakeTemplate(
    """project(@{camel}
    VERSION @{version}
    LANGUAGES CXX
)

# Version header generation (runs at build time, not configure time)
add_custom_target(generate_version_@{camel} ALL
    COMMAND ${CMAKE_COMMAND}
        -D SOURCE_DIR=${CMAKE_CURRENT_SOURCE_DIR}
        -D VERSION=${PROJECT_VERSION}
        -D VERSION_MAJOR=${PROJECT_VERSION_MAJOR}
        -D VERSION_MINOR=${PROJECT_VERSION_MINOR}
        -D VERSION_PATCH=${PROJECT_VERSION_PATCH}
        -D TEMPLATE=${CMAKE_CURRENT_SOURCE_DIR}/include/@{camel}/version.hpp.in
        -D OUTPUT=${CMAKE_CURRENT_SOURCE_DIR}/include/@{camel}/version.hpp
        -P ${CMAKE_LIBRARY_SUPPORT_DIR}/generate-version.cmake
    COMMENT "Generating version header for @{camel}"
)

set(sources src/@{camel}.cpp)

# Static library
add_library(@{camel} STATIC ${sources})
set_target_properties(@{camel} PROPERTIES OUTPUT_NAME @{camel})
target_include_directories(@{camel}
    PUBLIC
        $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies(@{camel} generate_version_@{camel})
if(ENABLE_COVERAGE)
    include(coverage)
    target_enable_coverage(TARGET @{camel})
endif()

# Shared library
add_library(@{camel}Shared SHARED ${sources})
set_target_properties(@{camel}Shared PROPERTIES
    OUTPUT_NAME @{camel}Shared
    VERSION     ${PROJECT_VERSION}
    SOVERSION   ${PROJECT_VERSION_MAJOR}
)
target_include_directories(@{camel}Shared
    PUBLIC
        $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies(@{camel}Shared generate_version_@{camel})

# Interface (header-only) library
add_library(@{camel}Interface INTERFACE)
target_include_directories(@{camel}Interface
    INTERFACE
        $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies(@{camel}Interface generate_version_@{camel})

# Tests
if(BUILD_TESTING)
    add_executable(@{camel}Tests tests/test@{pascal}.cpp)
    target_compile_options(@{camel}Tests PRIVATE -Werror)
    target_link_libraries(@{camel}Tests
        PRIVATE
            @{camel}
            GTest::gtest_main
    )
    include(GoogleTest)
    gtest_add_tests(TARGET @{camel}Tests)
    if(ENABLE_COVERAGE)
        target_enable_coverage(TARGET @{camel}Tests)
        # The 'coverage' target is global and runs every library's tests; the
        # first generated library declares it, the rest attach their test target
        # so all test executables are built before coverage runs.
        if(NOT TARGET coverage)
            add_coverage_report_target(TEST_TARGET @{camel}Tests)
        else()
            add_dependencies(coverage @{camel}Tests)
        endif()
    endif()
endif()

# Example
if(BUILD_EXAMPLES)
    add_executable(@{camel}Example examples/example.cpp)
    target_link_libraries(@{camel}Example PRIVATE @{camel})
endif()

# Install / export rules (scoped to this library via its own project())
include(config-template)
generate_config_template(PACKAGE_NAME "@{kebab}")

include(install-rules)
library_install_rules(
    PACKAGE_NAME "@{kebab}"
    NAMESPACE "@{kebab}"
    STATIC_TARGET @{camel}
    SHARED_TARGET @{camel}Shared
    INTERFACE_TARGET @{camel}Interface
)

# Packaging (CPack) is configured once for the whole monorepo by the root
# CMakeLists.txt, not per library.
"""
)


def render_header(n: NameForms) -> str:
    return _HEADER.substitute(camel=n.camel, pascal=n.pascal)


def render_version_in(n: NameForms) -> str:
    return _VERSION_IN.substitute(upper=n.upper)


def render_source(n: NameForms) -> str:
    return _SOURCE.substitute(camel=n.camel, pascal=n.pascal)


def render_test(n: NameForms) -> str:
    return _TEST.substitute(camel=n.camel, pascal=n.pascal)


def render_example(n: NameForms) -> str:
    return _EXAMPLE.substitute(camel=n.camel, pascal=n.pascal)


def render_library_cmake(n: NameForms, version: str) -> str:
    return _CMAKE.substitute(
        camel=n.camel,
        pascal=n.pascal,
        kebab=n.kebab,
        version=version,
    )


# --------------------------------------------------------------------------
# File planning / writing
# --------------------------------------------------------------------------

def planned_files(
    base: Path,
    n: NameForms,
    version: str,
    examples: bool = True,
    tests: bool = True,
) -> dict[Path, str]:
    """Map absolute paths (under ``base`` == libs/<camel>) to file contents."""
    files: dict[Path, str] = {
        base / "CMakeLists.txt": render_library_cmake(n, version),
        base / "include" / n.camel / f"{n.camel}.hpp": render_header(n),
        base / "include" / n.camel / "version.hpp.in": render_version_in(n),
        base / "src" / f"{n.camel}.cpp": render_source(n),
    }
    if tests:
        files[base / "tests" / f"test{n.pascal}.cpp"] = render_test(n)
    if examples:
        files[base / "examples" / "example.cpp"] = render_example(n)
    return files


def insert_subdirectory(text: str, camel: str) -> str:
    lines = text.split("\n")
    try:
        begin = next(i for i, l in enumerate(lines) if l.strip() == BEGIN_MARKER)
        end = next(i for i, l in enumerate(lines) if l.strip() == END_MARKER)
    except StopIteration:
        raise ValueError(
            "root CMakeLists.txt is missing the managed library-list markers "
            f"({BEGIN_MARKER!r} / {END_MARKER!r})"
        )

    names = {m.group(1) for l in lines[begin + 1 : end] if (m := _SUBDIR_RE.match(l))}
    names.add(camel)
    block = [f"add_subdirectory(libs/{name})" for name in sorted(names)]
    new_lines = lines[: begin + 1] + block + lines[end:]
    return "\n".join(new_lines)


def write_files(base: Path, files: dict[Path, str]) -> None:
    """Write all files atomically: stage in a temp dir, then rename into place."""
    libs_dir = base.parent
    libs_dir.mkdir(parents=True, exist_ok=True)
    staging = libs_dir / f".{base.name}.tmp-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging)
    try:
        for path, content in files.items():
            rel = path.relative_to(base)
            dest = staging / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content)
        os.replace(staging, base)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------

def add_library(
    root: Path,
    name: str,
    *,
    version: str = "0.1.0",
    examples: bool = True,
    tests: bool = True,
    dry_run: bool = False,
) -> NameForms:
    root = Path(root)
    n = derive_names(name)

    base = root / "libs" / n.camel
    if base.exists():
        raise FileExistsError(f"library already exists: {base}")

    root_cmake = root / "CMakeLists.txt"
    if not root_cmake.is_file():
        raise ValueError(f"root CMakeLists.txt not found at {root_cmake}")
    # Validate the markers up front so a missing-marker repo never gets a
    # half-written library tree.
    current = root_cmake.read_text()
    updated = insert_subdirectory(current, n.camel)

    files = planned_files(base, n, version, examples=examples, tests=tests)

    if dry_run:
        print(f"[dry-run] would create library '{n.camel}' ({n.kebab}) at {base}")
        for path in sorted(files):
            print(f"[dry-run]   {path.relative_to(root)}")
        print(f"[dry-run]   + add_subdirectory(libs/{n.camel}) in {root_cmake.name}")
        return n

    write_files(base, files)
    root_cmake.write_text(updated)
    print(f"Created library '{n.camel}' at {base.relative_to(root)} "
          f"and registered it in {root_cmake.name}")
    return n


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a new C++ library under libs/<name>/."
    )
    parser.add_argument("name", help="library name (any casing; e.g. mathUtils)")
    parser.add_argument("--version", default="0.1.0", help="initial version (default 0.1.0)")
    parser.add_argument("--no-examples", action="store_true", help="skip the examples/ file")
    parser.add_argument("--no-tests", action="store_true", help="skip the tests/ file")
    parser.add_argument(
        "--repo-root",
        default=str(Path(__file__).resolve().parent.parent),
        help="repository root containing CMakeLists.txt and libs/",
    )
    parser.add_argument("--dry-run", action="store_true", help="print actions; write nothing")
    args = parser.parse_args(argv)

    try:
        add_library(
            Path(args.repo_root),
            args.name,
            version=args.version,
            examples=not args.no_examples,
            tests=not args.no_tests,
            dry_run=args.dry_run,
        )
    except (ValueError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
