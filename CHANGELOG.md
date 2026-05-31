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
