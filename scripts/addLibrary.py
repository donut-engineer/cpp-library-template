#!/usr/bin/env python3
"""Scaffold a new C++ library under libs/ and wire it into CMakeLists.txt."""

from __future__ import annotations

import argparse
import re
import sys
from collections import namedtuple
from pathlib import Path

# ---------------------------------------------------------------------------
# Name derivation
# ---------------------------------------------------------------------------

Names = namedtuple("Names", ["camel", "pascal", "kebab", "upper"])


def _split_words(raw: str) -> list[str]:
    if "-" in raw or "_" in raw:
        return [w.lower() for w in re.split(r"[-_]+", raw) if w]
    if raw.isupper():
        return [raw.lower()]
    words = re.sub(r"([A-Z])", r" \1", raw).split()
    return [w.lower() for w in words if w]


def derive_names(raw: str) -> Names:
    words = _split_words(raw)
    camel = words[0] + "".join(w.capitalize() for w in words[1:])
    pascal = "".join(w.capitalize() for w in words)
    kebab = "-".join(words)
    upper = "_".join(w.upper() for w in words)
    return Names(camel=camel, pascal=pascal, kebab=kebab, upper=upper)


# ---------------------------------------------------------------------------
# File templates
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
    find_program(GCOVR_EXECUTABLE gcovr REQUIRED)
    add_custom_target({camel}Coverage
        COMMAND "${{CMAKE_COMMAND}}" -E make_directory
            "${{CMAKE_BINARY_DIR}}/{camel}Coverage/html"
        COMMAND ctest --output-on-failure
        COMMAND "${{GCOVR_EXECUTABLE}}"
            --root "${{CMAKE_SOURCE_DIR}}"
            --exclude ".*/googletest/.*"
            --exclude ".*/googlemock/.*"
            --exclude "/usr/.*"
            --html-details
                "${{CMAKE_BINARY_DIR}}/{camel}Coverage/html/index.html"
            --print-summary
            --fail-under-line 100
            "${{CMAKE_BINARY_DIR}}/libs/{camel}"
        COMMAND "${{CMAKE_COMMAND}}" -E echo
            "Coverage report: ${{CMAKE_BINARY_DIR}}/{camel}Coverage/html/index.html"
        WORKING_DIRECTORY "${{CMAKE_CURRENT_BINARY_DIR}}"
        DEPENDS {camel}Tests
        COMMENT "Running tests and generating coverage report"
    )
endif()

if(ENABLE_ASAN)
    target_enable_sanitizers(TARGET {camel}Tests ADDRESS UNDEFINED)
elseif(ENABLE_TSAN)
    target_enable_sanitizers(TARGET {camel}Tests THREAD UNDEFINED)
endif()
"""

_EXAMPLES_CMAKE_TEMPLATE = """\
add_executable({camel}Example {camel}Example.cpp)

target_link_libraries({camel}Example
    PRIVATE
        {camel}
)
"""

_README_TEMPLATE = """\
# {camel}

A C++ library providing [describe functionality here].

## Library Targets

| Target | Type | Use case |
|---|---|---|
| `{camel}` | Static (`.a` / `.lib`) | Link at compile time; no runtime dependency |
| `{camel}Shared` | Shared (`.so` / `.dll`) | Runtime linking; versioned with SOVERSION |
| `{camel}Interface` | Interface (header-only) | Include-only; no compiled artifact needed |

## Build

See the [repository README](../../README.md) for build system setup and available presets.

## License

MIT — see [LICENSE](../../LICENSE).
"""


# ---------------------------------------------------------------------------
# Workflow updaters
# ---------------------------------------------------------------------------

_WF_VOLUME = '            --volume "${{ github.workspace }}:/workspace:z" \\\n'
_WF_CONTAINER = "            devcontainer:ci \\\n"


def _insert_after_last(text: str, marker: str, new_content: str) -> str:
    idx = text.rfind(marker)
    if idx == -1:
        return text
    line_end = text.index("\n", idx) + 1
    return text[:line_end] + new_content + text[line_end:]


def _podman_scaffold_run(camel: str) -> str:
    return (
        "          podman run --rm \\\n"
        + _WF_VOLUME
        + _WF_CONTAINER
        + f"            python3 scripts/addLibrary.py --name {camel}\n"
    )


def _artifact_path_line(kebab: str) -> str:
    return (
        "            build/${{ matrix.preset }}/"
        + f"{kebab}-*.${{{{ matrix.package_ext }}}}\n"
    )


def _update_workflows(root: Path, dst: Names) -> list[str]:
    workflows = root / ".github" / "workflows"
    if not workflows.is_dir():
        return []

    updated: list[str] = []

    def _patch(name: str, transform) -> None:
        path = workflows / name
        if not path.is_file():
            return
        text = path.read_text(encoding="utf-8")
        new_text = transform(text)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            updated.append(f".github/workflows/{name} (updated)")

    def _update_format(text: str) -> str:
        return _insert_after_last(text, "scripts/addLibrary.py --name ", _podman_scaffold_run(dst.camel))

    def _update_linux(text: str) -> str:
        text = _insert_after_last(text, "scripts/addLibrary.py --name ", _podman_scaffold_run(dst.camel))
        text = _insert_after_last(text, "build/${{ matrix.preset }}/", _artifact_path_line(dst.kebab))
        return text

    def _update_macos(text: str) -> str:
        text = _insert_after_last(
            text,
            "scripts/addLibrary.py --name ",
            f"          python3 scripts/addLibrary.py --name {dst.camel}\n",
        )
        text = _insert_after_last(text, "build/${{ matrix.preset }}/", _artifact_path_line(dst.kebab))
        return text

    def _update_docs(text: str) -> str:
        # Each library's docs target is wired into the root 'docs' umbrella
        # target (see _update_root_cmake_docs), so the workflow keeps building
        # the stable '--target docs' and needs no per-library edits here.
        return _insert_after_last(text, "scripts/addLibrary.py --name ", _podman_scaffold_run(dst.camel))

    _patch("format.yml", _update_format)
    _patch("linux-ubuntu-24-x64.yml", _update_linux)
    _patch("macos-x64.yml", _update_macos)
    _patch("docs.yml", _update_docs)

    return updated


def _update_root_cmake_coverage(cmake_text: str, camel: str) -> str:
    """Add or update the coverage umbrella target in root CMakeLists.txt."""
    new_dep = f"    add_dependencies(coverage {camel}Coverage)\n"
    if "add_custom_target(coverage ALL)" not in cmake_text:
        return cmake_text + (
            "\nif(ENABLE_COVERAGE)\n"
            "    add_custom_target(coverage ALL)\n"
            + new_dep
            + "endif()\n"
        )
    coverage_start = cmake_text.index("if(ENABLE_COVERAGE)")
    endif_idx = cmake_text.index("endif()\n", coverage_start)
    return cmake_text[:endif_idx] + new_dep + cmake_text[endif_idx:]


def _update_root_cmake_docs(cmake_text: str, camel: str) -> str:
    """Add or update the docs umbrella target in root CMakeLists.txt.

    Each library's per-library '{camel}Docs' target is created only when
    BUILD_DOCS is on and Doxygen is found, so the dependency is guarded with
    if(TARGET ...) to keep configuration working when docs are unavailable.
    """
    new_dep = (
        f"    if(TARGET {camel}Docs)\n"
        f"        add_dependencies(docs {camel}Docs)\n"
        f"    endif()\n"
    )
    if "add_custom_target(docs)" not in cmake_text:
        return cmake_text + (
            "\nif(BUILD_DOCS)\n"
            "    add_custom_target(docs)\n"
            + new_dep
            + "endif()\n"
        )
    docs_start = cmake_text.index("if(BUILD_DOCS)")
    endif_idx = cmake_text.index("\nendif()\n", docs_start) + 1
    return cmake_text[:endif_idx] + new_dep + cmake_text[endif_idx:]


# ---------------------------------------------------------------------------
# Scaffolding
# ---------------------------------------------------------------------------

def add_library_command(
    root: Path,
    name: str,
    version: str = "1.0.0",
) -> list[str]:
    """Scaffold a new library under libs/ and register it in the root CMakeLists.txt.

    Returns a list of created/modified file paths.
    """
    dst = derive_names(name)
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
    _write(f"examples/{dst.camel}Example.cpp", _EXAMPLE_TEMPLATE.format(**ctx))
    _write("examples/CMakeLists.txt", _EXAMPLES_CMAKE_TEMPLATE.format(**ctx))
    _write("README.md", _README_TEMPLATE.format(**ctx))
    _write("docs/.gitkeep", "")

    root_cmake = root / "CMakeLists.txt"
    cmake_text = root_cmake.read_text(encoding="utf-8")
    new_cmake = cmake_text
    new_line = f"add_subdirectory(libs/{dst.camel})\n"
    if new_line not in new_cmake:
        coverage_marker = "\nif(ENABLE_COVERAGE)"
        if coverage_marker in new_cmake:
            idx = new_cmake.index(coverage_marker)
            new_cmake = new_cmake[:idx] + new_line + new_cmake[idx:]
        else:
            new_cmake += new_line
    new_cmake = _update_root_cmake_coverage(new_cmake, dst.camel)
    new_cmake = _update_root_cmake_docs(new_cmake, dst.camel)
    if new_cmake != cmake_text:
        root_cmake.write_text(new_cmake, encoding="utf-8")
        created.append("CMakeLists.txt (updated)")

    created.extend(_update_workflows(root, dst))

    return created


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scaffold a new C++ library under libs/.",
    )
    parser.add_argument("--name", required=True, help="Library name (e.g. myAwesomeLib)")
    parser.add_argument("--version", default="1.0.0", help="Initial version (default: 1.0.0)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    root = Path.cwd()
    created = add_library_command(root, args.name, args.version)
    print(f"Created library '{args.name}'. {len(created)} files created/updated.")
    for c in created:
        print(f"  {c}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
