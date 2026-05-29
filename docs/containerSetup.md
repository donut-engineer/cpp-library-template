# Container Setup

> Platform: Ubuntu 24.04 (Podman)

The repository provides a `.devcontainer/Dockerfile` that defines a self-contained Ubuntu 24.04 build environment with all project dependencies pre-installed. This is the recommended way to reproduce builds locally and is the environment used in CI.

## Prerequisites

Install Podman on Ubuntu 24.04:

```bash
sudo apt install -y podman
```

No other host-side build tools are required. All build dependencies are installed inside the container image.

## VS Code Dev Container Setup

The repository includes a `.devcontainer/` folder. VS Code can open the project directly inside the container, giving you the full build environment with C++ extensions pre-installed and git hooks configured automatically.

**Required one-time setup:**

1. Install the [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) extension.

2. Open the repository in VS Code and choose **Reopen in Container** when prompted, or run **Dev Containers: Reopen in Container** from the Command Palette (`Ctrl+Shift+P`).

VS Code will build the image from `.devcontainer/Dockerfile`, start the container, install the recommended extensions, and run `bash hooks/install.sh` automatically.

## Git Hooks

Install the repository's git hooks to catch formatting issues before committing:

```bash
bash hooks/install.sh
```

The pre-commit hook automatically formats staged `.cpp` and `.hpp` files against `.clang-format` and re-stages them before each commit. `clang-format` does not need to be installed on the host — the hook skips silently if no `clang-format` binary is found.

## Building the Container Image

From the repository root:

```bash
podman build -t devcontainer -f .devcontainer/Dockerfile .
```

Note: image tags must be lowercase.

This only needs to be repeated when `.devcontainer/Dockerfile` changes.

## Running Builds Inside the Container

Mount the repository into the container at `/workspace` and pass CMake commands directly. Build artifacts are written to the bind-mounted source directory and persist on the host.

### Configure and Build

```bash
podman run --rm \
  -v "$(pwd):/workspace:z" \
  --network=host \
  devcontainer \
  bash -c "cmake --preset linux-x64-clang-debug && cmake --build --preset linux-x64-clang-debug"
```

> `--network=host` is required during the first configure run for each preset. CMake's FetchContent downloads GoogleTest from GitHub at configure time. Subsequent builds reuse the cached download in `build/<preset>/_deps/` and do not require network access.

Note: if you have previously built locally and then run cmake configure through podman, cmake may get confused about cmake caches. Delete your build folder if you built locally before running podman. If the build folder was already generated with podman this can be ignored.

### Run Tests

```bash
podman run --rm \
  -v "$(pwd):/workspace:z" \
  devcontainer \
  ctest --preset linux-x64-clang-debug --output-on-failure
```

Replace `linux-x64-clang-debug` with any supported Linux preset.

## Available Linux Presets

| Preset | Target platform | Arch | Compiler |
|---|---|---|---|
| `linux-x64-clang-debug` | Linux | x64 | Clang 18 |
| `linux-x64-clang-release` | Linux | x64 | Clang 18 |
| `linux-x64-gcc-debug` | Linux | x64 | GCC |
| `linux-x64-gcc-release` | Linux | x64 | GCC |
| `linux-x64-cross-linux-arm64-clang-debug` | Linux | ARM64 | Clang 18 |
| `linux-x64-cross-linux-arm64-clang-release` | Linux | ARM64 | Clang 18 |
| `linux-x64-cross-windows-x64-clang-debug` | Windows | x64 | Clang 18 |
| `linux-x64-cross-windows-x64-clang-release` | Windows | x64 | Clang 18 |
| `linux-x64-clang-sanitizer-address` | Linux | x64 | Clang 18 |
| `linux-x64-gcc-sanitizer-address` | Linux | x64 | GCC |
| `linux-x64-clang-sanitizer-thread` | Linux | x64 | Clang 18 |
| `linux-x64-gcc-sanitizer-thread` | Linux | x64 | GCC |
| `linux-x64-clang-sanitizer-memory` | Linux | x64 | Clang 18 |

> ARM64 cross-compile presets produce binaries for ARM64 and cannot be executed on an x64 host. Use these presets for build verification only.

> Windows x64 cross-compile presets produce Windows executables (`.exe` / `.dll`) and cannot be executed on a Linux host. Use these presets for build verification only.

> Sanitizer presets build with `CMAKE_BUILD_TYPE=Debug` and enable `ENABLE_ASAN`, `ENABLE_TSAN`, or `ENABLE_MSAN`. They run tests but do not produce packages. ASan and TSan are mutually exclusive; MSan is Clang-only. All required runtime libraries (`libclang-rt-18-dev`) are pre-installed in the container image.

See [README.md](../README.md) for the full list of common CMake commands.
