# FindMyLibraryShared.cmake
# ----------------------------
# Finds the my-library shared library.
#
# Imported targets:
#   MyLibrary::myLibraryShared - shared library
#
# Cache variables:
#   MyLibraryShared_INCLUDE_DIR - directory containing myLibrary/myLibrary.hpp
#   MyLibraryShared_LIBRARY     - path to libmyLibraryShared.so

cmake_minimum_required(VERSION 3.25)

find_path(MyLibraryShared_INCLUDE_DIR
    NAMES myLibrary/myLibrary.hpp
    DOC   "my-library include directory"
)

find_library(MyLibraryShared_LIBRARY
    NAMES myLibraryShared
    DOC   "my-library shared library"
)

include(FindPackageHandleStandardArgs)
find_package_handle_standard_args(MyLibraryShared
    REQUIRED_VARS
        MyLibraryShared_INCLUDE_DIR
        MyLibraryShared_LIBRARY
)

if(MyLibraryShared_FOUND AND NOT TARGET MyLibrary::myLibraryShared)
    add_library(MyLibrary::myLibraryShared SHARED IMPORTED)
    set_target_properties(MyLibrary::myLibraryShared PROPERTIES
        IMPORTED_LOCATION             "${MyLibraryShared_LIBRARY}"
        INTERFACE_INCLUDE_DIRECTORIES "${MyLibraryShared_INCLUDE_DIR}"
    )
endif()

mark_as_advanced(
    MyLibraryShared_INCLUDE_DIR
    MyLibraryShared_LIBRARY
)
