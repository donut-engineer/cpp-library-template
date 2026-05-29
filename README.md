# cpp-library-template

![CI](https://github.com/donut-engineer/cpp-library-template/actions/workflows/linux-ubuntu-24-x64.yml/badge.svg?branch=develop)
![Format](https://github.com/donut-engineer/cpp-library-template/actions/workflows/format.yml/badge.svg?branch=develop)
![Docs CI](https://github.com/donut-engineer/cpp-library-template/actions/workflows/docs.yml/badge.svg?branch=develop)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docs](https://img.shields.io/badge/docs-github--pages-blue)](https://donut-engineer.github.io/cpp-library-template/)

A fully scaffolded C++ library template with CMake presets, static analysis, code coverage, unit testing, Doxygen documentation, and GitHub Actions CI/CD.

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

Requires **CMake 3.25+**, **Clang** or **GCC**, and **Ninja**.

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
| `macos-arm64-clang-debug` | macOS | ARM64 | Clang (Homebrew) | Debug |
| `macos-arm64-clang-release` | macOS | ARM64 | Clang (Homebrew) | Release |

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

---

## Developer Setup

- [Linux x64 (Ubuntu 24.04)](docs/ubuntu24X64Setup.md)
- [Container environment (Podman)](docs/containerSetup.md)
- [Windows cross-compilation](docs/windowsCrossCompileSetup.md)
- [Coding standards](docs/standards.md)
- [Deployment requirements](docs/deploymentRequirements.md)

**macOS ARM64:** Install Homebrew LLVM (`brew install llvm`) and CMake/Ninja (`brew install cmake ninja`), then use the `macos-arm64-clang-*` presets.

---

## License

MIT — see [LICENSE](LICENSE).
