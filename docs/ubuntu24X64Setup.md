# Linux x64 Developer Setup

> Platform: Ubuntu 24.04 x64

## Prerequisites

Install the following packages:

```bash
sudo apt update
sudo apt install -y git cmake ninja-build clang-18 lld-18 clang-format-18 clang-tidy-18
```

Ubuntu 24.04 ships CMake 3.28 and Clang 18 in the default repositories — no additional PPAs are required.

### GCC (Optional)

Only needed for the `linux-x64-gcc-*` presets:

```bash
sudo apt install -y g++ gcovr
```

### Clang Sanitizer Runtime (Optional)

Only needed for the `linux-x64-clang-sanitizer-*` presets (ASan, TSan, MSan). GCC sanitizer presets use the GCC runtime which ships with `g++`.

```bash
sudo apt install -y libclang-rt-18-dev
```

### ARM64 Cross-Compilation (Optional)

Only needed for the `linux-x64-cross-linux-arm64-clang-*` presets:

```bash
sudo apt install -y gcc-aarch64-linux-gnu libc6-dev-arm64-cross libstdc++-13-dev-arm64-cross
```

### Windows x64 Cross-Compilation (Optional)

Only needed for the `linux-x64-cross-windows-x64-clang-*` presets:

```bash
sudo apt install -y gcc-mingw-w64-x86-64 g++-mingw-w64-x86-64
```

## Git Hooks

Install the repository's git hooks to catch formatting issues before committing:

```bash
bash hooks/install.sh
```

The pre-commit hook automatically formats staged `.cpp` and `.hpp` files against `.clang-format` and re-stages them before each commit.

## Verify Installation

```bash
git --version
cmake --version
ninja --version
clang-18 --version
```

## Build Quickstart

```bash
# Configure
cmake --preset linux-x64-clang-debug

# Build
cmake --build --preset linux-x64-clang-debug

# Test
ctest --preset linux-x64-clang-debug
```

See [README.md](../README.md) for the full list of available presets and common commands.
