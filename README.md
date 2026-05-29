# cpp-library-template

![CI](https://github.com/donut-engineer/cpp-library-template/actions/workflows/linux-ubuntu-24-x64.yml/badge.svg?branch=develop)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docs](https://img.shields.io/badge/docs-github--pages-blue)](https://donut-engineer.github.io/cpp-library-template/)

A fully scaffolded C++ library template with CMake presets, static analysis, code coverage, sanitizers, unit testing, Doxygen documentation, and GitHub Actions CI/CD.

---

## Using This Template

To start a new library, copy this repo and do a find-and-replace across all files:

| Find | Replace with | Used for |
|---|---|---|
| `myLibrary` | `yourLibraryName` | CMake targets, source files, namespaces |
| `my-library` | `your-library-name` | Packages, install paths, CI artifact names |
| `MyLibrary` | `YourLibraryName` | Version macros, dev container name |
| `MY_LIBRARY_` | `YOUR_LIBRARY_` | C++ preprocessor macros |

Then rename:
- `include/myLibrary/` → `include/yourLibraryName/`
- `src/myLibrary.cpp` → `src/yourLibraryName.cpp`
- `tests/testMyLibrary.cpp` → `tests/testYourLibraryName.cpp`
- `cmake/my-library-config.cmake.in` → `cmake/your-library-name-config.cmake.in`

---

## Library Targets

Three build targets are provided out of the box:

| Target | Type | Use case |
|---|---|---|
| `myLibrary` | Static (`.a` / `.lib`) | Link at compile time; no runtime dependency |
| `myLibraryShared` | Shared (`.so` / `.dll`) | Runtime linking; versioned with SOVERSION |
| `myLibraryInterface` | Interface (header-only) | Include-only; no compiled artifact needed |

---

## Dependencies

This template uses [cmake-library-support](https://github.com/donut-engineer/cmake-library-support) via FetchContent.

---

## Build System

Requires **CMake 3.25+**, **Clang 18** or **GCC**, and **Ninja**.

### Available Presets

| Preset | Target platform | Arch | Compiler | Build type |
|---|---|---|---|---|
| `linux-x64-clang-debug` | Linux | x64 | Clang 18 | Debug |
| `linux-x64-clang-release` | Linux | x64 | Clang 18 | Release |
| `linux-x64-gcc-debug` | Linux | x64 | GCC | Debug |
| `linux-x64-gcc-release` | Linux | x64 | GCC | Release |
| `linux-x64-cross-linux-arm64-clang-debug` | Linux | ARM64 | Clang 18 | Debug |
| `linux-x64-cross-linux-arm64-clang-release` | Linux | ARM64 | Clang 18 | Release |
| `linux-x64-cross-windows-x64-clang-debug` | Windows | x64 | Clang 18 | Debug |
| `linux-x64-cross-windows-x64-clang-release` | Windows | x64 | Clang 18 | Release |
| `linux-x64-clang-sanitizer-address` | Linux | x64 | Clang 18 | Debug + ASan/UBSan |
| `linux-x64-gcc-sanitizer-address` | Linux | x64 | GCC | Debug + ASan/UBSan |
| `linux-x64-clang-sanitizer-thread` | Linux | x64 | Clang 18 | Debug + TSan/UBSan |
| `linux-x64-gcc-sanitizer-thread` | Linux | x64 | GCC | Debug + TSan/UBSan |
| `linux-x64-clang-sanitizer-memory` | Linux | x64 | Clang 18 | Debug + MSan/UBSan |

### Common Commands

```bash
# Configure
cmake --preset linux-x64-clang-debug

# Build
cmake --build --preset linux-x64-clang-debug --parallel $(nproc)

# Test
ctest --preset linux-x64-clang-debug --output-on-failure

# Coverage — Clang (requires llvm-18)
cmake --preset linux-x64-clang-debug -DENABLE_COVERAGE=ON
cmake --build --preset linux-x64-clang-debug --target coverage --parallel $(nproc)

# Coverage — GCC (requires gcovr)
cmake --preset linux-x64-gcc-debug -DENABLE_COVERAGE=ON
cmake --build --preset linux-x64-gcc-debug --target coverage --parallel $(nproc)

# Sanitizers — AddressSanitizer + UBSan
cmake --preset linux-x64-clang-sanitizer-address
cmake --build --preset linux-x64-clang-sanitizer-address --parallel $(nproc)
ctest --preset linux-x64-clang-sanitizer-address --output-on-failure

# Sanitizers — ThreadSanitizer + UBSan
cmake --preset linux-x64-clang-sanitizer-thread
cmake --build --preset linux-x64-clang-sanitizer-thread --parallel $(nproc)
ctest --preset linux-x64-clang-sanitizer-thread --output-on-failure

# Sanitizers — MemorySanitizer + UBSan (Clang only)
cmake --preset linux-x64-clang-sanitizer-memory
cmake --build --preset linux-x64-clang-sanitizer-memory --parallel $(nproc)
ctest --preset linux-x64-clang-sanitizer-memory --output-on-failure

# Install
cmake --install build/linux-x64-clang-debug

# Package (release presets only; filename includes compiler tag)
cmake --preset linux-x64-clang-release
cpack --preset linux-x64-clang-release   # → my-library-clang-<version>-Linux-x86_64.tar.gz

cmake --preset linux-x64-gcc-release
cpack --preset linux-x64-gcc-release     # → my-library-gnu-<version>-Linux-x86_64.tar.gz

# Documentation (requires doxygen)
cmake --build build/linux-x64-clang-release --target Docs
```

### CMake Options

| Option | Default | Description |
|---|---|---|
| `BUILD_TESTING` | `ON` | Build unit tests |
| `BUILD_EXAMPLES` | `OFF` | Build example programs |
| `BUILD_DOCS` | `ON` | Generate Doxygen documentation |
| `ENABLE_COVERAGE` | `OFF` | Instrument for code coverage (Clang: LLVM; GCC: gcovr) |
| `ENABLE_ASAN` | `OFF` | AddressSanitizer + UBSan (use the `sanitizer-address` presets) |
| `ENABLE_TSAN` | `OFF` | ThreadSanitizer + UBSan (use the `sanitizer-thread` presets) |
| `ENABLE_MSAN` | `OFF` | MemorySanitizer + UBSan — Clang only (use the `sanitizer-memory` preset) |

---

## Developer Setup

- [Linux x64 (Ubuntu 24.04)](docs/ubuntu24X64Setup.md)
- [Container environment (Podman)](docs/containerSetup.md)
- [Windows cross-compilation](docs/windowsCrossCompileSetup.md)
- [Coding standards](docs/standards.md)
- [Deployment requirements](docs/deploymentRequirements.md)

---

## License

MIT — see [LICENSE](LICENSE).
