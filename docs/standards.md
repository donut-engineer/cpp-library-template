# Coding Standards

`.clang-tidy` at the repository root is the source of truth for all enforced standards (naming conventions, static analysis, code complexity).
`.clang-format` at the repository root is the source of truth for code formatting (indentation, spacing, brace placement, line length).

### Dynamic Memory Management
- Dynamic memory is useful and has its place, but it should only be used at a "start up" portion of a program. Only use dynamic memory when it makes sense and only at startup.
