# FindMyLibraryStatic.cmake
# ----------------------------
# Finds the my-library static library.
#
# Imported targets:
#   MyLibrary::myLibrary - static library
#
# Cache variables:
#   MyLibraryStatic_INCLUDE_DIR - directory containing myLibrary/myLibrary.hpp
#   MyLibraryStatic_LIBRARY     - path to libmyLibrary.a

cmake_minimum_required(VERSION 3.25)

find_path(MyLibraryStatic_INCLUDE_DIR
    NAMES myLibrary/myLibrary.hpp
    DOC   "my-library include directory"
)

find_library(MyLibraryStatic_LIBRARY
    NAMES myLibrary
    DOC   "my-library static library"
)

include(FindPackageHandleStandardArgs)
find_package_handle_standard_args(MyLibraryStatic
    REQUIRED_VARS
        MyLibraryStatic_INCLUDE_DIR
        MyLibraryStatic_LIBRARY
)

if(MyLibraryStatic_FOUND AND NOT TARGET MyLibrary::myLibrary)
    add_library(MyLibrary::myLibrary STATIC IMPORTED)
    set_target_properties(MyLibrary::myLibrary PROPERTIES
        IMPORTED_LOCATION             "${MyLibraryStatic_LIBRARY}"
        INTERFACE_INCLUDE_DIRECTORIES "${MyLibraryStatic_INCLUDE_DIR}"
    )
endif()

mark_as_advanced(
    MyLibraryStatic_INCLUDE_DIR
    MyLibraryStatic_LIBRARY
)
