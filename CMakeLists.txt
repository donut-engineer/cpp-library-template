cmake_minimum_required(VERSION 3.25)

# Monorepo orchestrator. This repo ships a generator (tools/add_library.py), not
# a library: individual libraries live under libs/<name>/ and are scaffolded by
# the generator. Each libs/<name>/CMakeLists.txt is a self-contained subproject
# (its own project(), version header, targets, tests, install rules). Packaging
# (CPack) is aggregated here at the root into a single monorepo bundle.
project(cppLibraries
    VERSION 1.0.0
    LANGUAGES CXX
)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

find_program(CLANG_TIDY_EXE NAMES clang-tidy-18 clang-tidy REQUIRED)
set(CMAKE_CXX_CLANG_TIDY
    "${CLANG_TIDY_EXE}"
    "--config-file=${CMAKE_SOURCE_DIR}/.clang-tidy"
    "--use-color"
)

include(FetchContent)
FetchContent_Declare(cmake_library_support
    GIT_REPOSITORY https://github.com/donut-engineer/cmake-library-support.git
    GIT_TAG v2.2.0
)
FetchContent_MakeAvailable(cmake_library_support)

include(CTest)

option(ENABLE_COVERAGE "Enable code coverage instrumentation" OFF)
set(ENABLE_COVERAGE ${ENABLE_COVERAGE} CACHE BOOL "Enable code coverage instrumentation (requires llvm-cov/llvm-profdata)")

option(BUILD_TESTING "Build Tests" ON)
set(BUILD_TESTING ${BUILD_TESTING} CACHE BOOL "Build Tests")

option(BUILD_EXAMPLES "Build Examples" OFF)
set(BUILD_EXAMPLES ${BUILD_EXAMPLES} CACHE BOOL "Build Examples")

# GoogleTest is declared once for the whole monorepo; each generated library's
# test target links GTest::gtest_main.
if(BUILD_TESTING)
    FetchContent_Declare(
        googletest
        GIT_REPOSITORY https://github.com/google/googletest.git
        GIT_TAG        v1.15.2
    )
    # Prevent gtest from overriding the parent project's compiler/linker settings on Windows
    set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
    # Prevent GoogleTest's install rules from leaking into CPack
    set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)
    FetchContent_MakeAvailable(googletest)
    # Disable clang-tidy and warnings on third-party GTest/GMock targets
    set_target_properties(gtest gtest_main gmock gmock_main PROPERTIES
        CXX_CLANG_TIDY ""
        SYSTEM TRUE
    )
endif()

find_package(Doxygen)

# Documentation (monorepo-wide: documents every library under libs/)
option(BUILD_DOCS "Build Documentation" ON)
set(BUILD_DOCS ${BUILD_DOCS} CACHE BOOL "Build Documentation")

if(BUILD_DOCS AND DOXYGEN_FOUND)
    set(DOXYGEN_PROJECT_NAME "${PROJECT_NAME}")
    set(DOXYGEN_OUTPUT_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/docs")
    set(DOXYGEN_GENERATE_HTML YES)
    set(DOXYGEN_GENERATE_LATEX NO)
    set(DOXYGEN_USE_MDFILE_AS_MAINPAGE "${CMAKE_SOURCE_DIR}/README.md")
    set(DOXYGEN_GENERATE_TREEVIEW YES)
    set(DOXYGEN_DISABLE_INDEX NO)
    set(DOXYGEN_FULL_SIDEBAR NO)
    set(DOXYGEN_SEARCHENGINE NO)

    doxygen_add_docs(Docs
        "${CMAKE_SOURCE_DIR}/README.md"
        "${CMAKE_SOURCE_DIR}/docs"
        "${CMAKE_SOURCE_DIR}/libs"
        COMMENT "Generating API documentation"
    )
endif()

# Generated libraries are registered below by tools/add_library.py. Do not edit
# the lines between the markers by hand.
# === BEGIN GENERATED LIBRARY LIST (managed by tools/add_library.py) ===
# === END GENERATED LIBRARY LIST ===

# Packaging: one aggregate archive for every library installed above.
include(package-rules)
string(TOLOWER "${CMAKE_CXX_COMPILER_ID}" _compiler_tag)
library_package_rules(
    PACKAGE_NAME "cpp-libraries-${_compiler_tag}"
    DESCRIPTION "C++ Libraries monorepo"
)
