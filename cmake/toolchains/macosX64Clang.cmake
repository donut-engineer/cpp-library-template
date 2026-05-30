set(CMAKE_C_COMPILER clang)
set(CMAKE_CXX_COMPILER clang++)
# Homebrew LLVM's llvm-ar produces GNU-format archives that macOS ld cannot read.
# Pin to BSD ar (/usr/bin/ar) so static libraries are always in a format macOS ld accepts.
set(CMAKE_AR /usr/bin/ar)
set(CMAKE_RANLIB /usr/bin/ranlib)
