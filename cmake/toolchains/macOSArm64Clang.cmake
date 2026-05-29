set(CMAKE_C_COMPILER   /opt/homebrew/opt/llvm/bin/clang)
set(CMAKE_CXX_COMPILER /opt/homebrew/opt/llvm/bin/clang++)

# Apple's linker requires Mach-O archives; llvm-ar produces GNU format.
set(CMAKE_AR     /usr/bin/ar)
set(CMAKE_RANLIB /usr/bin/ranlib)
