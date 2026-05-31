# Architecture

This document explains the design decisions behind the template structure for
contributors and anyone evaluating it as a starting point.

## Repository Layout

```
cpp-library-template/
├── .devcontainer/       # Reproducible build environment (Podman/Docker)
├── .github/             # CI/CD workflows, issue templates, PR template
├── cmake/toolchains/    # Per-platform CMake toolchain files
├── docs/                # Developer setup and standards documentation
├── hooks/               # Git pre-commit hook (auto-format on commit)
└── libs/myLibrary/      # The library itself (replace with your library)
    ├── include/         # Public headers
    ├── src/             # Translation units
    ├── tests/           # Unit tests (GoogleTest)
    ├── examples/        # Runnable example programs
    └── docs/            # Hand-written API guides (Doxygen mainpage + extras)
```

Multiple libraries can live side-by-side under `libs/`. The root
`CMakeLists.txt` adds each subdirectory and is the single entry point for
all presets.

## Build System

### Why cmake-library-support

Hand-rolling CMake install rules, version header generation, and CPack
configuration is repetitive and error-prone. The
[cmake-library-support](https://github.com/donut-engineer/cmake-library-support)
module encapsulates those patterns into three calls:

- `generate_config_template` — writes a `<package>-config.cmake.in` file so
  downstream consumers can call `find_package` after install.
- `library_install_rules` — sets up `install()` rules for headers, targets,
  and the generated config files with correct `COMPONENT` grouping.
- `library_package_rules` — configures CPack with sensible defaults (name,
  version, architecture, format).

Using it as a `FetchContent` dependency keeps the template self-contained
without requiring a system-level install of build tooling.

### Why FetchContent Over System Packages for Dependencies

`FetchContent` pins exact versions in source control, making CI reproduciblity
trivial. Find-package-based workflows require users to install matching system
packages before configuring, which creates environment drift between
contributors and CI.

### Three-Target Structure

Every library exposes three CMake targets:

| Target | Type | When to use |
|---|---|---|
| `myLibrary` | Static (`.a`/`.lib`) | Default; no runtime deployment dependency |
| `myLibraryShared` | Shared (`.so`/`.dll`) | When multiple consumers share one binary |
| `myLibraryInterface` | Interface/header-only | When all logic is in headers |

All three are installed and exported so downstream consumers can choose.
SOVERSION is set on the shared target to support parallel installations of
incompatible major versions on Linux.

### Version Header Generation

`include/myLibrary/version.hpp.in` is a CMake template processed at **build
time** (not configure time) by a custom target. This allows the version string
to include commit metadata (via cmake-library-support's `generate-version.cmake`
module) on non-release builds without requiring `git` at configure time.

The generated `version.hpp` is `.gitignore`d because it is derived output; it
lands in the source tree (not the binary tree) so it is available as a public
installed header without extra include-path setup for consumers.

## CI/CD Design

### Container-Based Reproducibility

All Linux CI jobs run inside a Podman container built from
`.devcontainer/Dockerfile`. This eliminates "works on my machine" failures from
system package version drift. The container image is built once per Dockerfile
change and cached as a tar archive keyed by the Dockerfile hash. Subsequent
jobs restore the cache and load the image, avoiding a rebuild on every run.

The same Dockerfile drives both CI and local development (via VS Code Dev
Containers), so the environments are identical.

### macOS CI

macOS jobs run directly on the GitHub-hosted runner using Homebrew LLVM.
Container-based isolation is not used because macOS runners do not support
Podman or Docker with Linux containers. Homebrew LLVM is added first to PATH
so that `clang`, `clang++`, `clang-tidy`, and `clang-format` resolve to the
same LLVM version used on Linux, not Apple's bundled Clang.

### Workflow Orchestration

`main.yml` is the single entry point; it calls reusable workflows
(`linux-ubuntu-24-x64.yml`, `macos-x64.yml`, `format.yml`, `docs.yml`) as
jobs. Reusable workflows allow each platform/check to be developed and
tested independently while the orchestrating workflow controls ordering and
conditions.

- Format and platform builds run in parallel after the container image is ready.
- GitHub Pages docs deploy on every push to `develop` (latest state) and on
  release tags (stable docs).
- GitHub Releases are created on tag pushes only, assembling artifacts from
  all package jobs.

### Coverage

Coverage is measured separately from the normal debug build because
instrumentation changes binary behaviour (disabled optimisations, extra
counters). The debug preset is reconfigured with `-DENABLE_COVERAGE=ON` and
rebuilt against the `coverage` target. Clang builds use LLVM source-based
coverage; GCC builds use gcovr. Results are uploaded to Codecov for badge
tracking and trend analysis.

## Static Analysis

`.clang-tidy` enables a broad set of checks and treats all warnings as errors.
Key design choices:

- **Naming conventions use PascalCase for functions and methods.** This is
  deliberately different from the C++ standard library convention. It makes
  user code visually distinct from STL calls at a glance, which reduces
  confusion in large codebases.
- **Magic numbers are selectively allowed** (0, 1, powers of two up to 256,
  0.0, 1.0) because banning them unconditionally creates noise in low-level
  bit-manipulation code.
- **Function length and cognitive complexity caps** are set conservatively to
  catch design problems early, not just style issues.

## Cross-Compilation

Two cross-compile targets are provided:

- **Linux ARM64** — using Clang with `--target aarch64-linux-gnu` and the
  system sysroot from `gcc-aarch64-linux-gnu`. Useful for embedded Linux and
  Raspberry Pi targets.
- **Windows x64** — using Clang with `--target x86_64-w64-mingw32` and the
  MinGW-w64 sysroot. The MinGW runtime must be dynamically linked (see
  `docs/deploymentRequirements.md` for the GPL licensing rationale).

Cross-compile presets skip test execution because the produced binaries cannot
run on the Linux host. Packages are produced as `.tar.gz` for Linux targets
and `.zip` for Windows targets to match platform conventions.
