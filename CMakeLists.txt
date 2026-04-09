cmake_minimum_required(VERSION 3.25)

project(myLibrary
    VERSION 0.1.0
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
FetchContent_Declare(cmake_utilities
    GIT_REPOSITORY https://github.com/tcarter690/cmake-utilities.git
    GIT_TAG develop
)
FetchContent_MakeAvailable(cmake_utilities)
include(${cmake_utilities_SOURCE_DIR}/cmake/cmake-utilities.cmake)

include(CTest)

option(ENABLE_COVERAGE "Enable code coverage instrumentation" OFF)
set(ENABLE_COVERAGE ${ENABLE_COVERAGE} CACHE BOOL "Enable code coverage instrumentation (requires llvm-cov/llvm-profdata)")

# Version header generation (runs at build time, not configure time)
add_custom_target(generate_version ALL
    COMMAND ${CMAKE_COMMAND}
        -D SOURCE_DIR=${CMAKE_SOURCE_DIR}
        -D VERSION=${PROJECT_VERSION}
        -D VERSION_MAJOR=${PROJECT_VERSION_MAJOR}
        -D VERSION_MINOR=${PROJECT_VERSION_MINOR}
        -D VERSION_PATCH=${PROJECT_VERSION_PATCH}
        -D TEMPLATE=${CMAKE_SOURCE_DIR}/include/myLibrary/version.hpp.in
        -D OUTPUT=${CMAKE_BINARY_DIR}/include/myLibrary/version.hpp
        -P ${CMAKE_UTILITIES_DIR}/generate-version.cmake
    COMMENT "Generating version header"
)

# Library Building
add_subdirectory(src)

# Testing
option(BUILD_TESTING "Build Tests" ON)
set(BUILD_TESTING ${BUILD_TESTING} CACHE BOOL "Build Tests")
if(BUILD_TESTING)
    add_subdirectory(tests)
endif()

# Examples
option(BUILD_EXAMPLES "Build Examples" OFF)
set(BUILD_EXAMPLES ${BUILD_EXAMPLES} CACHE BOOL "Build Examples")
if(BUILD_EXAMPLES)
    add_subdirectory(examples)
endif()

find_package(Doxygen)

# Documentation
option(BUILD_DOCS "Build Documentation" ON)
set(BUILD_DOCS ${BUILD_DOCS} CACHE BOOL "Build Documentation")

if(BUILD_DOCS AND DOXYGEN_FOUND)
    set(DOXYGEN_PROJECT_NAME "${PROJECT_NAME}")
    set(DOXYGEN_PROJECT_NUMBER "${PROJECT_VERSION}")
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
        "${CMAKE_SOURCE_DIR}/include"
        COMMENT "Generating API documentation"
    )
endif()

include(find-modules)
generate_find_static_module(
    MODULE_NAME "MyLibraryStatic"
    NAMESPACE "MyLibrary"
    TARGET_NAME "myLibrary"
    HEADER_NAME "myLibrary/myLibrary.hpp"
    PACKAGE_DOC "my-library"
)
generate_find_shared_module(
    MODULE_NAME "MyLibraryShared"
    NAMESPACE "MyLibrary"
    TARGET_NAME "myLibraryShared"
    HEADER_NAME "myLibrary/myLibrary.hpp"
    PACKAGE_DOC "my-library"
)
generate_find_interface_module(
    MODULE_NAME "MyLibraryInterface"
    NAMESPACE "MyLibrary"
    TARGET_NAME "myLibraryInterface"
    HEADER_NAME "myLibrary/myLibrary.hpp"
    PACKAGE_DOC "my-library"
)

include(config-template)
generate_config_template(PACKAGE_NAME "my-library")

include(install-rules)
library_install_rules(
    PACKAGE_NAME "my-library"
    NAMESPACE "my-library"
    STATIC_TARGET myLibrary
    SHARED_TARGET myLibraryShared
    INTERFACE_TARGET myLibraryInterface
)

include(package-rules)
library_package_rules(
    PACKAGE_NAME "my-library"
    DESCRIPTION "My Library C++ Library"
)
