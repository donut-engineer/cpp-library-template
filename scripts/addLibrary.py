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
    if(NOT TARGET coverage)
        add_coverage_report_target(TEST_TARGET {camel}Tests)
    endif()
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
    new_line = f"add_subdirectory(libs/{dst.camel})\n"
    if new_line not in cmake_text:
        cmake_text += new_line
        root_cmake.write_text(cmake_text, encoding="utf-8")
        created.append("CMakeLists.txt (updated)")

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
