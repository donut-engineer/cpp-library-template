FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    ca-certificates \
    cmake \
    ninja-build \
    clang-18 \
    lld-18 \
    g++ \
    gcc-aarch64-linux-gnu \
    libc6-dev-arm64-cross \
    libstdc++-13-dev-arm64-cross \
    gcc-mingw-w64-x86-64 \
    g++-mingw-w64-x86-64 \
    clang-format-18 \
    clang-tidy-18 \
    doxygen \
    llvm-18-dev \
    llvm-18-runtime \
    libclang-rt-18-dev \
    gcovr \
    python3 \
    python3-pytest \
    python3-pytest-cov \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
