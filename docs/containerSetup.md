# Container Setup

> Platform: Ubuntu 24.04 (Podman)

The repository provides a `MyLibraryDevContainer` at the root that defines a self-contained Ubuntu 24.04 build environment with all project dependencies pre-installed. This is the recommended way to reproduce builds locally and is the environment used in CI.

## Prerequisites

Install Podman on Ubuntu 24.04:

```bash
sudo apt install -y podman
```

No other host-side build tools are required. All build dependencies are installed inside the container image.

## Git Hooks

Install the repository's git hooks to catch formatting issues before committing:

```bash
bash hooks/install.sh
```

The pre-commit hook automatically formats staged `.cpp` and `.hpp` files against `.clang-format` and re-stages them before each commit. `clang-format` does not need to be installed on the host — the hook skips silently if no `clang-format` binary is found.

## Building the Container Image

From the repository root:

```bash
podman build -t my-library-dev -f MyLibraryDevContainer .
```

Note: image tags must be lowercase.

This only needs to be repeated when `MyLibraryDevContainer` changes.

## Running Builds Inside the Container

Mount the repository into the container at `/workspace` and pass CMake commands directly. Build artifacts are written to the bind-mounted source directory and persist on the host.

### Configure and Build

```bash
podman run --rm \
  -v "$(pwd):/workspace:z" \
  --network=host \
  my-library-dev \
  bash -c "cmake --preset linux-x64-debug && cmake --build --preset linux-x64-debug"
```

> `--network=host` is required during the first configure run for each preset. CMake's FetchContent downloads GoogleTest from GitHub at configure time. Subsequent builds reuse the cached download in `build/<preset>/_deps/` and do not require network access.

Note: if you have previously built locally and then run cmake configure through podman, cmake may get confused about cmake caches. Delete your build folder if you built locally before running podman. If the build folder was already generated with podman this can be ignored.

### Run Tests

```bash
podman run --rm \
  -v "$(pwd):/workspace:z" \
  my-library-dev \
  ctest --preset linux-x64-debug --output-on-failure
```

Replace `linux-x64-debug` with any supported Linux preset.

## Available Linux Presets

| Preset | Description |
|---|---|
| `linux-x64-debug` | Linux x64 Debug |
| `linux-x64-release` | Linux x64 Release |
| `linux-x64-cross-arm-debug` | Linux x64 Cross-compile ARM Debug |
| `linux-x64-cross-arm-release` | Linux x64 Cross-compile ARM Release |
| `linux-x64-cross-windows-x64-debug` | Linux x64 Cross-compile Windows x64 Debug |
| `linux-x64-cross-windows-x64-release` | Linux x64 Cross-compile Windows x64 Release |

> ARM cross-compile presets produce binaries for ARM and cannot be executed on an x64 host. Use these presets for build verification only.

> Windows x64 cross-compile presets produce Windows executables (`.exe` / `.dll`) and cannot be executed on a Linux host. Use these presets for build verification only.

See [README.md](../README.md) for the full list of common CMake commands.
