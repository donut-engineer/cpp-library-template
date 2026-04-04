# FindMyLibraryInterface.cmake
# --------------------------------
# Finds the my-library header-only interface library.
#
# Imported targets:
#   MyLibrary::myLibraryInterface - interface (header-only) library
#
# Cache variables:
#   MyLibraryInterface_INCLUDE_DIR - directory containing myLibrary/myLibrary.hpp

cmake_minimum_required(VERSION 3.25)

find_path(MyLibraryInterface_INCLUDE_DIR
    NAMES myLibrary/myLibrary.hpp
    DOC   "my-library include directory"
)

include(FindPackageHandleStandardArgs)
find_package_handle_standard_args(MyLibraryInterface
    REQUIRED_VARS MyLibraryInterface_INCLUDE_DIR
)

if(MyLibraryInterface_FOUND AND NOT TARGET MyLibrary::myLibraryInterface)
    add_library(MyLibrary::myLibraryInterface INTERFACE IMPORTED)
    set_target_properties(MyLibrary::myLibraryInterface PROPERTIES
        INTERFACE_INCLUDE_DIRECTORIES "${MyLibraryInterface_INCLUDE_DIR}"
    )
endif()

mark_as_advanced(MyLibraryInterface_INCLUDE_DIR)
