cmake_minimum_required(VERSION 3.25)

project(cpp-library-template LANGUAGES CXX)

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
    GIT_TAG v2.5.0
)
FetchContent_MakeAvailable(cmake_library_support)

include(CTest)

option(ENABLE_COVERAGE "Enable code coverage instrumentation" OFF)
set(ENABLE_COVERAGE ${ENABLE_COVERAGE} CACHE BOOL "Enable code coverage instrumentation (requires llvm-cov/llvm-profdata)")

option(ENABLE_ASAN "Enable AddressSanitizer + UBSan" OFF)
set(ENABLE_ASAN ${ENABLE_ASAN} CACHE BOOL "Enable AddressSanitizer + UBSan")

option(ENABLE_TSAN "Enable ThreadSanitizer + UBSan" OFF)
set(ENABLE_TSAN ${ENABLE_TSAN} CACHE BOOL "Enable ThreadSanitizer + UBSan")

option(ENABLE_MSAN "Enable MemorySanitizer + UBSan (Clang only)" OFF)
set(ENABLE_MSAN ${ENABLE_MSAN} CACHE BOOL "Enable MemorySanitizer + UBSan (Clang only)")
if(ENABLE_MSAN AND NOT CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    message(FATAL_ERROR "ENABLE_MSAN requires Clang (active compiler: ${CMAKE_CXX_COMPILER_ID})")
endif()

option(BUILD_TESTING "Build Tests" ON)
set(BUILD_TESTING ${BUILD_TESTING} CACHE BOOL "Build Tests")

option(BUILD_EXAMPLES "Build Examples" OFF)
set(BUILD_EXAMPLES ${BUILD_EXAMPLES} CACHE BOOL "Build Examples")

option(BUILD_DOCS "Build Documentation" ON)
set(BUILD_DOCS ${BUILD_DOCS} CACHE BOOL "Build Documentation")

add_subdirectory(libs/myLibrary)
