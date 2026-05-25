# Deployment Requirements

## Windows Toolchain — MinGW Runtime Linking

### Restriction
**Statically linking the MinGW runtime into any executable is prohibited.**

This applies to all executables built against the Windows toolchains (`linux-x64-cross-windows-x64-clang-*`).

### Rationale
The MinGW-w64 runtime libraries are licensed under the GPL with the GCC Runtime Library Exception. While the exception permits commercial and closed-source use, statically linking the runtime embeds GPL-licensed code directly into the executable, which introduces avoidable copyleft risk for downstream distributors.

### What is Permitted
- **Dynamic linking** of MinGW runtime DLLs (e.g., `libstdc++-6.dll`, `libgcc_s_seh-1.dll`) — the runtime remains a separate component and the exception applies clearly.
- **Distributing `.a` static libraries** — these contain only compiled object code from project sources and do not embed MinGW runtime code. Copyleft concern does not apply.
