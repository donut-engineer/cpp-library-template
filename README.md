# cpp-library-template

![CI](https://github.com/donut-engineer/cpp-library-template/actions/workflows/linux-ubuntu-24-x64.yml/badge.svg?branch=develop)
![macOS](https://github.com/donut-engineer/cpp-library-template/actions/workflows/macos-x64.yml/badge.svg?branch=develop)
![Format](https://github.com/donut-engineer/cpp-library-template/actions/workflows/format.yml/badge.svg?branch=develop)
![Docs CI](https://github.com/donut-engineer/cpp-library-template/actions/workflows/docs.yml/badge.svg?branch=develop)
[![Coverage](https://codecov.io/gh/donut-engineer/cpp-library-template/branch/develop/graph/badge.svg)](https://codecov.io/gh/donut-engineer/cpp-library-template)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docs](https://img.shields.io/badge/docs-github--pages-blue)](https://donut-engineer.github.io/cpp-library-template/)

A fully scaffolded C++ library template with CMake presets, static analysis, code coverage, sanitizers, unit testing, Doxygen documentation, and GitHub Actions CI/CD.

---

## What's Included

Everything you need to ship a production-quality C++ library — configured and wired together from day one.

**Build system**
- CMake 3.25+ with Ninja and `CMakePresets.json` — no manual configure flags
- 8 presets covering Linux x64, ARM64 (cross), and Windows x64 (cross) in Debug/Release
- Dual-compiler support: Clang 18 and GCC, each with their own preset and CI job
- Three library output types: static (`.a`/`.lib`), shared (`.so`/`.dll`), and header-only interface

**Code quality**
- clang-tidy static analysis, enforced as CI hard errors (all warnings → errors)
- clang-format auto-formatting, checked on every pull request
- Naming conventions and complexity limits defined in `.clang-tidy` and verified on every build

**Testing & coverage**
- GoogleTest integrated via CMake FetchContent — no manual install
- CTest runner with preset-aware test discovery
- LLVM source-based coverage report (Clang) and gcovr HTML report (GCC), both as CMake targets

**Documentation**
- Doxygen configured and wired to a CMake `Docs` target
- Auto-published to GitHub Pages on every push to `develop`

**CI/CD**
- GitHub Actions pipeline: build → format check → test → coverage → docs deploy
- CPack packaging produces compiler-tagged release archives (e.g. `my-library-clang-1.0.0-Linux-x86_64.tar.gz`)

**Developer environment**
- VS Code devcontainer with Podman support — same toolchain in local dev and CI
- Governance files: `CONTRIBUTING.md`, `SECURITY.md`, PR template, MIT license, semantic versioning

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

---

## Library Targets

Three build targets are provided out of the box:

| Target | Type | Use case |
|---|---|---|
| `myLibrary` | Static (`.a` / `.lib`) | Link at compile time; no runtime dependency |
| `myLibraryShared` | Shared (`.so` / `.dll`) | Runtime linking; versioned with SOVERSION |
| `myLibraryInterface` | Interface (header-only) | Include-only; no compiled artifact needed |

---

## Consuming the Library

After running `cmake --install`, link against the installed package from
another CMake project:

```cmake
find_package(my-library REQUIRED)
target_link_libraries(myTarget PRIVATE my-library::myLibrary)
```

Or consume it directly via FetchContent without installing:

```cmake
include(FetchContent)
FetchContent_Declare(
    myLibrary
    GIT_REPOSITORY https://github.com/your-org/your-library.git
    GIT_TAG        v1.0.0
)
FetchContent_MakeAvailable(myLibrary)

target_link_libraries(myTarget PRIVATE my-library::myLibrary)
```

Available imported targets: `my-library::myLibrary` (static),
`my-library::myLibraryShared` (shared), `my-library::myLibraryInterface`
(header-only).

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
| `macos-x64-clang-debug` | macOS | x64 | Clang | Debug |
| `macos-x64-clang-release` | macOS | x64 | Clang | Release |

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

---

## Developer Setup

- [Linux x64 (Ubuntu 24.04)](docs/ubuntu24X64Setup.md)
- [macOS x64](docs/macosX64Setup.md)
- [Container environment (Podman)](docs/containerSetup.md)
- [Windows cross-compilation](docs/windowsCrossCompileSetup.md)
- [Coding standards](docs/standards.md)
- [Deployment requirements](docs/deploymentRequirements.md)
- [Architecture](docs/architecture.md)

---

## License

MIT — see [LICENSE](LICENSE).
