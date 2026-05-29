# Static library
if(ENABLE_COVERAGE)
    include(coverage)
endif()

if(ENABLE_ASAN OR ENABLE_TSAN OR ENABLE_MSAN)
    include(sanitizers)
endif()

set(sources myLibrary.cpp)

add_library(myLibrary STATIC ${sources})
set_target_properties(myLibrary PROPERTIES OUTPUT_NAME myLibrary)
target_include_directories(myLibrary
    PUBLIC
        $<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
        $<BUILD_INTERFACE:${CMAKE_BINARY_DIR}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies(myLibrary myLibrary_generate_version)
if(ENABLE_COVERAGE)
    target_enable_coverage(TARGET myLibrary)
endif()

if(ENABLE_ASAN)
    target_enable_sanitizers(TARGET myLibrary ADDRESS UNDEFINED)
elseif(ENABLE_TSAN)
    target_enable_sanitizers(TARGET myLibrary THREAD UNDEFINED)
elseif(ENABLE_MSAN)
    target_enable_sanitizers(TARGET myLibrary MEMORY UNDEFINED)
endif()

# Shared library
add_library(myLibraryShared SHARED ${sources})
set_target_properties(myLibraryShared PROPERTIES
    OUTPUT_NAME  myLibraryShared
    VERSION      ${PROJECT_VERSION}
    SOVERSION    ${PROJECT_VERSION_MAJOR}
)
target_include_directories(myLibraryShared
    PUBLIC
        $<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
        $<BUILD_INTERFACE:${CMAKE_BINARY_DIR}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies(myLibraryShared myLibrary_generate_version)

# Interface (header-only) library
add_library(myLibraryInterface INTERFACE)
target_include_directories(myLibraryInterface
    INTERFACE
        $<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
        $<BUILD_INTERFACE:${CMAKE_BINARY_DIR}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies(myLibraryInterface myLibrary_generate_version)
