include(FetchContent)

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

if(ENABLE_COVERAGE)
    include(coverage)
endif()

if(ENABLE_ASAN OR ENABLE_TSAN OR ENABLE_MSAN)
    include(sanitizers)
endif()

# Disable clang-tidy and warnings on third-party GTest/GMock targets
set_target_properties(gtest gtest_main gmock gmock_main PROPERTIES
    CXX_CLANG_TIDY ""
    SYSTEM TRUE
)

# MSan requires every object in the binary to be instrumented — instrument gtest/gmock too
if(ENABLE_MSAN)
    foreach(_gtest_target gtest gtest_main gmock gmock_main)
        target_enable_sanitizers(TARGET ${_gtest_target} MEMORY UNDEFINED)
    endforeach()
endif()

add_executable(myLibraryTests testMyLibrary.cpp)

target_compile_options(myLibraryTests PRIVATE -Werror)

target_link_libraries(myLibraryTests
    PRIVATE
        myLibrary
        GTest::gtest_main
)

include(GoogleTest)
gtest_add_tests(TARGET myLibraryTests)

if(ENABLE_COVERAGE)
    target_enable_coverage(TARGET myLibraryTests)
    add_coverage_report_target(TEST_TARGET myLibraryTests)
endif()

if(ENABLE_ASAN)
    target_enable_sanitizers(TARGET myLibraryTests ADDRESS UNDEFINED)
elseif(ENABLE_TSAN)
    target_enable_sanitizers(TARGET myLibraryTests THREAD UNDEFINED)
elseif(ENABLE_MSAN)
    target_enable_sanitizers(TARGET myLibraryTests MEMORY UNDEFINED)
endif()
