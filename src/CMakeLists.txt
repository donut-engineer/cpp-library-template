# Static library
if(ENABLE_COVERAGE)
    include(${CMAKE_SOURCE_DIR}/cmake/coverage.cmake)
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
add_dependencies(myLibrary generate_version)
if(ENABLE_COVERAGE)
    target_enable_coverage(myLibrary)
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
add_dependencies(myLibraryShared generate_version)

# Interface (header-only) library
add_library(myLibraryInterface INTERFACE)
target_include_directories(myLibraryInterface
    INTERFACE
        $<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
        $<BUILD_INTERFACE:${CMAKE_BINARY_DIR}/include>
        $<INSTALL_INTERFACE:include>
)
add_dependencies(myLibraryInterface generate_version)
