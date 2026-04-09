# cpp-library-template

A fully scaffolded C++ library template with CMake presets, static analysis, code coverage, unit testing, Doxygen documentation, and GitHub Actions CI/CD.

---

## Using This Template

To start a new library, copy this repo and do a find-and-replace across all files:

| Find | Replace with | Used for |
|---|---|---|
| `myLibrary` | `yourLibraryName` | CMake targets, source files, namespaces |
| `my-library` | `your-library-name` | Packages, install paths, CI artifact names |
| `MyLibrary` | `YourLibraryName` | Find modules, version macros, DevContainer |
| `MY_LIBRARY_` | `YOUR_LIBRARY_` | C++ preprocessor macros |

Then rename:
- `MyLibraryDevContainer` → `YourLibraryNameDevContainer`
- `include/myLibrary/` → `include/yourLibraryName/`
- `src/myLibrary.cpp` → `src/yourLibraryName.cpp`
- `tests/testMyLibrary.cpp` → `tests/testYourLibraryName.cpp`
- `cmake/my-library-config.cmake.in` → `cmake/your-library-name-config.cmake.in`
- `cmake/FindMyLibrary*.cmake` → `cmake/FindYourLibraryName*.cmake`

---

## Library Targets

Three build targets are provided out of the box:

| Target | Type | Use case |
|---|---|---|
| `myLibrary` | Static (`.a` / `.lib`) | Link at compile time; no runtime dependency |
| `myLibraryShared` | Shared (`.so` / `.dll`) | Runtime linking; versioned with SOVERSION |
| `myLibraryInterface` | Interface (header-only) | Include-only; no compiled artifact needed |

---

## Authentication

This template uses [cmake-utilities](https://github.com/tcarter690/cmake-utilities) via FetchContent. Since that is a private repository, Git must be configured to authenticate over HTTPS.

### 1. Set `GH_TOKEN`

```bash
export GH_TOKEN="ghp_your_token_here"
```

### 2. Configure Git credential helper

```bash
git config --global credential.helper '!f() { echo "username=x-access-token"; echo "password=${GH_TOKEN}"; }; f'
```

This keeps the token out of URLs entirely. If a clone fails, error messages will only show `https://github.com/...` with no embedded secret — safe for CI logs and terminal output.

---

## Build System

Requires **CMake 3.25+**, **Clang 18**, and **Ninja**.

### Available Presets

| Preset | Platform | Arch | Build type |
|---|---|---|---|
| `linux-x64-debug` | Linux | x64 | Debug |
| `linux-x64-release` | Linux | x64 | Release |
| `linux-x64-cross-arm-debug` | Linux | ARM | Debug |
| `linux-x64-cross-arm-release` | Linux | ARM | Release |
| `windows-x64-debug` | Windows | x64 | Debug |
| `windows-x64-release` | Windows | x64 | Release |
| `windows-x64-cross-arm-debug` | Windows | ARM | Debug |
| `windows-x64-cross-arm-release` | Windows | ARM | Release |

### Common Commands

```bash
# Configure
cmake --preset linux-x64-debug

# Build
cmake --build --preset linux-x64-debug --parallel $(nproc)

# Test
ctest --preset linux-x64-debug --output-on-failure

# Coverage (requires llvm-18)
cmake --preset linux-x64-debug -DENABLE_COVERAGE=ON
cmake --build --preset linux-x64-debug --target coverage --parallel $(nproc)

# Install
cmake --install build/linux-x64-debug

# Package (release preset only)
cmake --preset linux-x64-release
cpack --preset linux-x64-release

# Documentation (requires doxygen)
cmake --build build/linux-x64-release --target Docs
```

### CMake Options

| Option | Default | Description |
|---|---|---|
| `BUILD_TESTING` | `ON` | Build unit tests |
| `BUILD_EXAMPLES` | `OFF` | Build example programs |
| `BUILD_DOCS` | `ON` | Generate Doxygen documentation |
| `ENABLE_COVERAGE` | `OFF` | Instrument for LLVM coverage (100% required) |

---

## Developer Setup

- [Linux x64 (Ubuntu 24.04)](docs/ubuntu24X64Setup.md)
- [Container environment (Podman)](docs/containerSetup.md)
- [Windows 11 x64](docs/windows11X64Setup.md)
- [Coding standards](docs/standards.md)
- [Deployment requirements](docs/deploymentRequirements.md)
