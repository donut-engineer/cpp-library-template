# Windows x64 Cross-Compilation Setup

> Host platform: Ubuntu 24.04 x64

This project cross-compiles for Windows x64 from Linux using Clang 18 and the MinGW-w64 sysroot. Native Windows development is not supported.

## Prerequisites

Install the base build tools from [Linux x64 Developer Setup](ubuntu24X64Setup.md), then add the MinGW cross-compilation packages:

```bash
sudo apt install -y gcc-mingw-w64-x86-64 g++-mingw-w64-x86-64
```

These provide the MinGW headers, CRT, and libstdc++ at `/usr/x86_64-w64-mingw32/`.

## Available Presets

| Preset | Build type |
|---|---|
| `linux-x64-cross-windows-x64-clang-debug` | Debug |
| `linux-x64-cross-windows-x64-clang-release` | Release |

## Build Quickstart

```bash
# Configure
cmake --preset linux-x64-cross-windows-x64-clang-debug

# Build
cmake --build --preset linux-x64-cross-windows-x64-clang-debug

# Package (release only)
cmake --preset linux-x64-cross-windows-x64-clang-release
cpack --preset linux-x64-cross-windows-x64-clang-release
```

Cross-compiled Windows binaries (`.exe`, `.dll`) cannot be executed on a Linux host. Use these presets for build and package verification only.

## MinGW Runtime Linking

See [Deployment Requirements](deploymentRequirements.md) for restrictions on statically linking the MinGW runtime.

See [README.md](../README.md) for the full list of available presets and common commands.
