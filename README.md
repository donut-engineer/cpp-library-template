# cpp-library-template

![CI](https://github.com/donut-engineer/cpp-library-template/actions/workflows/linux-ubuntu-24-x64.yml/badge.svg?branch=develop)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docs](https://img.shields.io/badge/docs-github--pages-blue)](https://donut-engineer.github.io/cpp-library-template/)

A fully scaffolded C++ library template with CMake presets, static analysis, code coverage, unit testing, Doxygen documentation, and GitHub Actions CI/CD.

---

## Adding a Library

This repo ships a generator instead of a checked-in stub library. Scaffold a new
self-contained library under `libs/<name>/` with:

```bash
python3 tools/add_library.py myLibrary
```

Run it once per library — it is safe to run repeatedly to add multiple libraries to the
same repo (it refuses to overwrite an existing one). The name may be given in any casing
(`myLibrary`, `MyLibrary`, `my-library`, `MY_LIBRARY`); the generator derives every form
it needs: camelCase namespace/targets, kebab-case package name, PascalCase class, and the
`UPPER_SNAKE_` macro prefix. Each run creates a `libs/<name>/` with a public header, a
source file, a version template, a GoogleTest test, an example, and a self-contained
`CMakeLists.txt`, and registers the library in the root `CMakeLists.txt`.

Options: `--version X.Y.Z` (default `0.1.0`), `--no-examples`, `--no-tests`, `--dry-run`.

Generated libraries are intentionally **not committed** — CI regenerates them to verify
the generator. To work on the generator itself, run its test suite:

```bash
pytest tools/tests/
```

---

## Library Targets

Each generated library `<name>` provides three build targets:

| Target | Type | Use case |
|---|---|---|
| `<name>` | Static (`.a` / `.lib`) | Link at compile time; no runtime dependency |
| `<name>Shared` | Shared (`.so` / `.dll`) | Runtime linking; versioned with SOVERSION |
| `<name>Interface` | Interface (header-only) | Include-only; no compiled artifact needed |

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

### Common Commands

```bash
# Scaffold at least one library first (the repo ships no library of its own)
python3 tools/add_library.py myLibrary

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

# Package (one aggregate archive for all libraries; filename includes compiler tag)
cmake --preset linux-x64-clang-release
cpack --preset linux-x64-clang-release   # → cpp-libraries-clang-<version>-Linux-x86_64.tar.gz

cmake --preset linux-x64-gcc-release
cpack --preset linux-x64-gcc-release     # → cpp-libraries-gnu-<version>-Linux-x86_64.tar.gz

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

---

## License

MIT — see [LICENSE](LICENSE).
