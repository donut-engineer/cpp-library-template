project(myLibrary
    VERSION 1.0.1
    LANGUAGES CXX
)

# Version header generation (runs at build time, not configure time)
add_custom_target(myLibrary_generate_version ALL
    COMMAND ${CMAKE_COMMAND}
        -D SOURCE_DIR=${CMAKE_CURRENT_SOURCE_DIR}
        -D VERSION=${PROJECT_VERSION}
        -D VERSION_MAJOR=${PROJECT_VERSION_MAJOR}
        -D VERSION_MINOR=${PROJECT_VERSION_MINOR}
        -D VERSION_PATCH=${PROJECT_VERSION_PATCH}
        -D TEMPLATE=${CMAKE_CURRENT_SOURCE_DIR}/include/myLibrary/version.hpp.in
        -D OUTPUT=${CMAKE_CURRENT_SOURCE_DIR}/include/myLibrary/version.hpp
        -P ${CMAKE_LIBRARY_SUPPORT_DIR}/generate-version.cmake
    COMMENT "Generating myLibrary version header"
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
    set(DOXYGEN_PROJECT_NAME "${PROJECT_NAME}")
    set(DOXYGEN_PROJECT_NUMBER "${PROJECT_VERSION}")
    set(DOXYGEN_OUTPUT_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/docs")
    set(DOXYGEN_GENERATE_HTML YES)
    set(DOXYGEN_GENERATE_LATEX NO)
    set(DOXYGEN_USE_MDFILE_AS_MAINPAGE "${CMAKE_CURRENT_SOURCE_DIR}/README.md")
    set(DOXYGEN_GENERATE_TREEVIEW YES)
    set(DOXYGEN_DISABLE_INDEX NO)
    set(DOXYGEN_FULL_SIDEBAR NO)
    set(DOXYGEN_SEARCHENGINE NO)

    doxygen_add_docs(Docs
        "${CMAKE_CURRENT_SOURCE_DIR}/README.md"
        "${CMAKE_CURRENT_SOURCE_DIR}/docs"
        "${CMAKE_CURRENT_SOURCE_DIR}/include"
        COMMENT "Generating API documentation"
    )
endif()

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
string(TOLOWER "${CMAKE_CXX_COMPILER_ID}" _compiler_tag)
library_package_rules(
    PACKAGE_NAME "my-library-${_compiler_tag}"
    DESCRIPTION "My Library C++ Library"
)
