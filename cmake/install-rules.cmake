include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

# Override the default CMAKE_INSTALL_DOCDIR to match the package name convention.
set(CMAKE_INSTALL_DOCDIR "share/doc/my-library")

# Install static library target
install(
    TARGETS myLibrary
    EXPORT my-library-static-targets
    ARCHIVE
        DESTINATION ${CMAKE_INSTALL_LIBDIR}
        COMPONENT Static
    INCLUDES DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
)

# Install shared library target
install(
    TARGETS myLibraryShared
    EXPORT my-library-shared-targets
    LIBRARY
        DESTINATION ${CMAKE_INSTALL_LIBDIR}
        COMPONENT Shared
    RUNTIME
        DESTINATION ${CMAKE_INSTALL_BINDIR}
        COMPONENT Shared
    INCLUDES DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
)

# Install interface library target
install(
    TARGETS myLibraryInterface
    EXPORT my-library-interface-targets
    INCLUDES DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
    COMPONENT Interface
)

# Install public headers for each component
foreach(_comp Static Shared Interface)
    install(
        DIRECTORY ${PROJECT_SOURCE_DIR}/include/
        DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
        COMPONENT ${_comp}
    )
endforeach()

# Install the export sets
install(
    EXPORT my-library-static-targets
    FILE my-library-static-targets.cmake
    NAMESPACE my-library::
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/my-library
    COMPONENT Static
)

install(
    EXPORT my-library-shared-targets
    FILE my-library-shared-targets.cmake
    NAMESPACE my-library::
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/my-library
    COMPONENT Shared
)

install(
    EXPORT my-library-interface-targets
    FILE my-library-interface-targets.cmake
    NAMESPACE my-library::
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/my-library
    COMPONENT Interface
)

# Generate the package config and version files
configure_package_config_file(
    ${PROJECT_SOURCE_DIR}/cmake/my-library-config.cmake.in
    ${PROJECT_BINARY_DIR}/my-library-config.cmake
    INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/my-library
)

write_basic_package_version_file(
    ${PROJECT_BINARY_DIR}/my-library-config-version.cmake
    VERSION ${PROJECT_VERSION}
    COMPATIBILITY SameMajorVersion
)

# Install cmake config files for each component
foreach(_comp Static Shared Interface)
    install(
        FILES
            ${PROJECT_BINARY_DIR}/my-library-config.cmake
            ${PROJECT_BINARY_DIR}/my-library-config-version.cmake
        DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/my-library
        COMPONENT ${_comp}
    )
endforeach()

# Install the component-specific find modules for module-mode find_package
install(
    FILES ${PROJECT_SOURCE_DIR}/cmake/FindMyLibraryStatic.cmake
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/my-library
    COMPONENT Static
)

install(
    FILES ${PROJECT_SOURCE_DIR}/cmake/FindMyLibraryShared.cmake
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/my-library
    COMPONENT Shared
)

install(
    FILES ${PROJECT_SOURCE_DIR}/cmake/FindMyLibraryInterface.cmake
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/my-library
    COMPONENT Interface
)

# Install generated documentation
if(BUILD_DOCS AND DOXYGEN_FOUND)
    install(
        DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/docs/html/"
        DESTINATION "${CMAKE_INSTALL_DOCDIR}"
        COMPONENT Docs
        OPTIONAL
    )
endif()
