# Contributing

Thank you for your interest in this project.

---

## Using This Template

To start a new library, follow the substitution guide in [README.md](README.md#using-this-template), then rename the files listed there.

For developer environment setup, see:

- [Linux x64 (Ubuntu 24.04)](docs/ubuntu24X64Setup.md)
- [macOS x64](docs/macosX64Setup.md)
- [Container environment (Podman)](docs/containerSetup.md)
- [Windows cross-compilation](docs/windowsCrossCompileSetup.md)

For coding standards and deployment constraints, see:

- [Coding Standards](docs/standards.md)
- [Deployment Requirements](docs/deploymentRequirements.md)

---

## Contributing Back to the Template

### Workflow

1. Fork the repository and create a feature branch off `develop`.
2. Make your changes.
3. Open a pull request targeting `develop`.

### Requirements

- **CI must pass.** All pull requests are gated on the GitHub Actions CI pipeline.
- **Clang-tidy is zero-tolerance.** All warnings are treated as errors.
- **100% line coverage is required.** New or modified code must be exercised by unit tests. Verify with:

  ```bash
  cmake --preset linux-x64-clang-debug -DENABLE_COVERAGE=ON
  cmake --build --preset linux-x64-clang-debug --target coverage --parallel $(nproc)
  ```

- **Follow the coding standards** in [docs/standards.md](docs/standards.md) and enforced by `.clang-tidy`.
- **Follow the deployment requirements** in [docs/deploymentRequirements.md](docs/deploymentRequirements.md), particularly regarding MinGW runtime linking.

### Verifying Formatting Locally

The pre-commit hook formats staged files automatically, but you can also run
a dry-run check manually across all library source files:

```bash
find libs -name '*.cpp' -o -name '*.hpp' | xargs clang-format --dry-run -Werror
```

To apply formatting in-place:

```bash
find libs -name '*.cpp' -o -name '*.hpp' | xargs clang-format -i
```

If you have not installed the git hooks yet, run:

```bash
bash hooks/install.sh
```

### Commit Style

Use concise, imperative-mood commit messages (e.g., `Add ARM cross-compile preset`, `Fix coverage target on release builds`).

---

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
