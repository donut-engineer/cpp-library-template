# macOS x64 Developer Environment Setup

This guide covers setting up a native macOS development environment. Clang is
provided by Homebrew LLVM; Apple Clang is not used because it does not ship
clang-tidy.

## Prerequisites

Install [Homebrew](https://brew.sh), then run:

```bash
brew install cmake ninja llvm doxygen gcovr
```

Add Homebrew LLVM to your PATH (add this to `~/.zshrc` or `~/.bashrc`):

```bash
export PATH="$(brew --prefix llvm)/bin:$PATH"
```

Reload your shell or run `source ~/.zshrc`, then verify:

```bash
clang --version        # should show Homebrew LLVM, not Apple clang
clang-tidy --version
cmake --version        # must be 3.25+
ninja --version
```

## Git Hooks

From the repository root:

```bash
bash hooks/install.sh
```

This installs the pre-commit hook that auto-formats staged `.cpp` and `.hpp`
files with `clang-format` before each commit.

## Building

```bash
# Configure
cmake --preset macos-x64-clang-debug

# Build
cmake --build --preset macos-x64-clang-debug --parallel $(sysctl -n hw.logicalcpu)

# Test
ctest --preset macos-x64-clang-debug --output-on-failure

# Release build + package
cmake --preset macos-x64-clang-release
cmake --build --preset macos-x64-clang-release --parallel $(sysctl -n hw.logicalcpu)
cpack --preset macos-x64-clang-release
```

## Notes

- Sanitizer presets are not provided for macOS. Use the Linux container
  environment for sanitizer runs.
- Cross-compilation (ARM64, Windows) is not supported from macOS hosts in this
  template. Use the Linux environment for cross-compile targets.
