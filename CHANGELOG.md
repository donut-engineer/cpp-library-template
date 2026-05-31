# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- `scripts/manage.py` utility with two subcommands: `init` (renames placeholder library names across all files and directories on first clone) and `add-library` (scaffolds a new library under `libs/` with all boilerplate and registers it in the root `CMakeLists.txt`).
- `tests/python/test_manage.py` — 29 pytest unit tests for `manage.py`, written test-first following Red-Green-Refactor TDD.
- `.github/workflows/python-utils.yml` reusable GitHub Actions workflow that runs the Python test suite on every PR; integrated into `main.yml`.
- `.github/workflows/manage-integration.yml` reusable GitHub Actions workflow that runs `manage.py init` + `manage.py add-library`, then configures, builds, and tests the result with `linux-x64-clang-debug`; integrated into `main.yml`.
- GCC compiler support with `linux-x64-gcc-debug` and `linux-x64-gcc-release` presets; both run tests and coverage.
- LLVM source-based code coverage target (`cmake --build . --target coverage`) for Clang builds; gcovr-based coverage for GCC builds.
- GCC release packages produced separately from Clang; package names include a compiler tag (`my-library-clang-*` / `my-library-gnu-*`) to prevent filename collisions.
- `LICENSE` (MIT).
- `CONTRIBUTING.md` with template-usage guide and upstream contribution workflow.
- `SECURITY.md` with supported-versions policy and vulnerability reporting instructions.
- `.github/PULL_REQUEST_TEMPLATE.md` with summary, change-type, testing, and checklist sections.

### Changed
- ARM cross-compile target upgraded from 32-bit (`arm-linux-gnueabihf`) to 64-bit (`aarch64-linux-gnu`); devcontainer packages updated accordingly.
- All CMake preset names standardised to kebab-case with explicit compiler tags (e.g. `linux-x64-clang-debug`, `linux-x64-cross-linux-arm64-clang-release`); docs workflow updated to reference renamed presets.
- Migrated from `cmake-utilities v1.1.0` to `cmake-library-support v2.1.3`; updated root `CMakeLists.txt`, `src/CMakeLists.txt`, `tests/CMakeLists.txt`, and `README.md` accordingly.
- Updated `cmake-library-support` dependency from `v2.1.3` to `v2.2.0`.
- Updated `cmake-library-support` dependency from `v2.2.0` to `v2.5.0`.
- Windows cross-compile documentation rewritten in `docs/windowsCrossCompileSetup.md`; stale `docs/windows11X64Setup.md` removed.

### Fixed
- Windows CI workflow now expects `.zip` package artifact instead of `.tar.gz`.
- `version.hpp.in` moved out of `include/` so the template is not installed as a public header; generated `include/myLibrary/version.hpp` is now git-ignored.

## [1.0.1] - 2026-04-09

### Fixed
- Version number in `CMakeLists.txt`.

## [1.0.0] - 2026-04-09

### Added
- C++ library template with static, shared, and interface (header-only) targets.
- `cmake-utilities` integration for build support (coverage, versioning, install rules, packaging).
- Windows x64 cross-compile support and matching CMake presets.
- GitHub Actions CI/CD pipelines for Linux x64 builds and Windows cross-compile.
- Clang-tidy static analysis, LLVM source-based code coverage, and Doxygen documentation targets.

[Unreleased]: https://github.com/donut-engineer/cpp-library-template/compare/v1.0.1...HEAD
[1.0.1]: https://github.com/donut-engineer/cpp-library-template/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/donut-engineer/cpp-library-template/releases/tag/v1.0.0
