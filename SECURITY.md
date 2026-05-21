# Security Policy

## Supported Versions

Security fixes are applied to the latest release only. No backports are made to prior versions.

| Version | Supported |
|---|---|
| Latest release | Yes |
| Prior releases | No |

## Scope

This template does not ship application code or network-facing functionality. The primary security surface is:

- **Build-system dependencies** fetched via CMake FetchContent (GoogleTest, cmake-library-support).
- **CI/CD configuration** (GitHub Actions workflows).
- **Toolchain configuration** (clang-tidy rules, MinGW runtime linking policy).

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Use GitHub's private vulnerability reporting feature:

1. Go to the **Security** tab of this repository.
2. Click **"Report a vulnerability"**.
3. Provide a description of the issue, affected component, and steps to reproduce.

You will receive a response within 7 days. If the issue is confirmed, a fix will be released and credited in [CHANGELOG.md](CHANGELOG.md).
