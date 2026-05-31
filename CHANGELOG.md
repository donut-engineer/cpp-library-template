# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- `scripts/addLibrary.py` — single-purpose script that scaffolds a complete C++ library skeleton under `libs/<name>/` (header, source, tests, examples, docs, CMake, README, version header) and registers it in the root `CMakeLists.txt`; replaces the previous `manage.py` approach.
- `tests/python/test_addLibrary.py` — 22 pytest tests for `addLibrary.py`, written test-first following Red-Green-Refactor TDD; enforces 100% line coverage via `--cov-fail-under=100`.
- `.github/workflows/python-utils.yml` reusable GitHub Actions workflow that runs the Python test suite on every PR; integrated into `main.yml`.

### Changed
- Removed the placeholder `libs/myLibrary/` skeleton from the repository. Libraries are now generated at runtime by running `python3 scripts/addLibrary.py --name <yourLibraryName>`.
- Each build workflow (`linux-ubuntu-24-x64`, `format`, `docs`) now scaffolds `myLibrary` as its first step, making the integration test implicit in every CI run.
- Each library's Doxygen target is now named `<camelName>Docs` (e.g. `myLibraryDocs`) to prevent CMake target collisions when multiple libraries coexist.

### Removed
- `scripts/manage.py` and its `init` + `add-library` subcommand approach; replaced by `addLibrary.py`.
- `.github/workflows/manage-integration.yml`; integration coverage is now provided by the main CI workflows.
- GCC compiler support with `linux-x64-gcc-debug` and `linux-x64-gcc-release` presets; both run tests and coverage.
- LLVM source-based code coverage target (`cmake --build . --target coverage`) for Clang builds; gcovr-based coverage for GCC builds.
- GCC release packages produced separately from Clang; package names include a compiler tag (`my-library-clang-*` / `my-library-gnu-*`) to prevent filename collisions.
- `LICENSE` (MIT).
- `CONTRIBUTING.md` with template-usage guide and upstream contribution workflow.
- `SECURITY.md` with supported-versions policy and vulnerability reporting instructions.
- `.github/PULL_REQUEST_TEMPLATE.md` with summary, change-type, testing, and checklist sections.
- macOS x64 CI workflow (`macos-x64.yml`) with Clang debug and release presets; runs directly on the GitHub-hosted macOS runner using Homebrew LLVM.
- `macos-x64-clang-debug` and `macos-x64-clang-release` CMake presets.
- `cmake/toolchains/macosX64Clang.cmake` toolchain file for macOS.
- `docs/macosX64Setup.md` developer environment setup guide for macOS.
- Codecov coverage reporting; coverage results are uploaded after the debug build coverage step.
- Coverage badge in `README.md` (requires `CODECOV_TOKEN` secret).
- Format and macOS CI badges in `README.md`.
- `.github/dependabot.yml` for automated GitHub Actions dependency update alerts.
- `.github/CODEOWNERS` assigning default review ownership.
- `docs/architecture.md` documenting template design decisions and rationale.
- `libs/myLibrary/docs/README.md` explaining the purpose of the library docs directory.
- Downstream consumption examples (`find_package` and `FetchContent`) in `README.md`.
- `docs/macosX64Setup.md` linked from `README.md` and `CONTRIBUTING.md` developer setup sections.

### Changed
- ARM cross-compile target upgraded from 32-bit (`arm-linux-gnueabihf`) to 64-bit (`aarch64-linux-gnu`); devcontainer packages updated accordingly.
- All CMake preset names standardised to kebab-case with explicit compiler tags (e.g. `linux-x64-clang-debug`, `linux-x64-cross-linux-arm64-clang-release`); docs workflow updated to reference renamed presets.
- Migrated from `cmake-utilities v1.1.0` to `cmake-library-support v2.1.3`; updated root `CMakeLists.txt`, `src/CMakeLists.txt`, `tests/CMakeLists.txt`, and `README.md` accordingly.
- Updated `cmake-library-support` dependency from `v2.1.3` to `v2.2.0`.
- Updated `cmake-library-support` dependency from `v2.2.0` to `v2.5.0`.
- Windows cross-compile documentation rewritten in `docs/windowsCrossCompileSetup.md`; stale `docs/windows11X64Setup.md` removed.
- `docs/standards.md` expanded with naming convention rationale, file organisation rules, documentation requirements, testing standards, memory management policy, complexity limits, and allowed magic numbers.
- GitHub Pages now also deploys on pushes to `develop` (not only on release tags), keeping the live docs current during active development.
- `CODE_OF_CONDUCT.md` updated to separate conduct and security reporting channels and cross-reference `SECURITY.md`.

### Fixed
- Windows CI workflow now expects `.zip` package artifact instead of `.tar.gz`.
- `version.hpp.in` moved out of `include/` so the template is not installed as a public header; generated `include/myLibrary/version.hpp` is now git-ignored.
- `CONTRIBUTING.md` coverage command referenced the non-existent preset `linux-x64-debug`; corrected to `linux-x64-clang-debug`.
- `README.md` template rename instructions referenced `cmake/my-library-config.cmake.in`, which is generated internally by `cmake-library-support` and does not exist in the repository; the instruction has been removed.
- `MyLibrary` placeholder destructor declared `virtual` without any polymorphic intent, adding an unnecessary vtable pointer; `virtual` removed.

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
