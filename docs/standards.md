# Coding Standards

`.clang-tidy` at the repository root is the authoritative source for all
enforced naming conventions, static analysis checks, and complexity limits.
`.clang-format` is the authoritative source for code formatting. This document
explains the rationale behind the non-obvious choices.

All violations are treated as hard build errors (`WarningsAsErrors: '*'` in `.clang-tidy`).

---

## Naming Conventions

Enforced by `readability-identifier-naming` in `.clang-tidy`.

| Element | Convention | Example |
|---|---|---|
| Namespaces | `camelBack` | `myLibrary` |
| Classes, structs, enums | `CamelCase` | `MyLibrary`, `ErrorCode` |
| Enum values | `UPPER_CASE` | `ERROR_NOT_FOUND` |
| Functions and methods | `CamelCase` | `ComputeResult()` |
| Variables | `camelBack` | `bufferSize` |
| Constants and `constexpr` | `UPPER_CASE` | `MAX_BUFFER_SIZE` |
| Macros | `UPPER_CASE` | `MY_LIBRARY_VERSION` |

**Why CamelCase for functions?** Using PascalCase for functions and methods
makes user-defined code visually distinct from C++ standard library calls
(`std::sort`, `std::find`) and Boost-style snake_case APIs at a glance. In
large codebases with heavy STL use, the difference in call-site appearance
reduces the cognitive overhead of distinguishing between library and
application code.

---

## File Organisation

- One class per header file. The filename matches the class name in `camelBack`
  (e.g., `class MyWidget` lives in `myWidget.hpp`).
- Public headers live under `include/<libraryName>/`. Implementation details
  that must be in headers (templates, `inline` functions) belong in
  `include/<libraryName>/detail/`.
- Each `.cpp` file includes its own header first, before any other include,
  to verify the header is self-contained.

---

## Formatting Rules

Enforced by `.clang-format` (based on LLVM style).

| Rule | Value |
|---|---|
| Column limit | 100 characters |
| Indent width | 4 spaces (no tabs) |
| Brace style | Attach (K&R — opening brace on same line) |
| Access modifier offset | `-4` (flush with class body) |
| Pointer / reference alignment | Left (`int* p`, `int& r`) |
| Include sorting | Regrouped, case-sensitive |
| Short functions on one line | Inline only |
| Short `if` on one line | Never |

---

## Static Analysis

Enforced by `.clang-tidy` on every build. The following check categories are active:

| Category | What it catches |
|---|---|
| `bugprone-*` | Common mistake patterns (easily swapped params disabled) |
| `cert-*` | CERT C++ Coding Standard violations |
| `clang-analyzer-*` | Clang static analyzer: memory, null dereference, etc. |
| `cppcoreguidelines-*` | C++ Core Guidelines (magic numbers and array-decay disabled) |
| `misc-*` | Miscellaneous correctness checks |
| `modernize-*` (selected) | C++17 idioms: `nullptr`, `override`, `using`, smart pointers, etc. |
| `performance-*` | Unnecessary copies, missed move semantics, etc. |
| `readability-*` | Naming, function size, complexity (see limits below) |

**Complexity limits** (from `.clang-tidy` `CheckOptions`):

- Maximum function length: **74 lines**
- Maximum cognitive complexity per function: **25**
- Allowed integer literals without a named constant: `0, 1, 2, 8, 16, 32, 64, 128, 255, 256`
- Allowed floating-point literals without a named constant: `0.0, 1.0`

---

## Documentation

Use Doxygen comment syntax (`///` or `/** */`) on all public API declarations.
Every public class, function, and non-obvious parameter should have a brief
description.

```cpp
/// @brief Computes the result for the given input.
/// @param input Must be non-negative.
/// @return The computed result, or -1 on error.
int ComputeResult(int input);
```

Do not document the obvious. `/// Default constructor.` above a
`= default` constructor adds noise without value.

Doxygen is generated via `cmake --build <preset> --target Docs` and published automatically to GitHub Pages.

---

## Testing

- Each public function must have at least one test that exercises its
  observable behaviour (not just coverage for its own sake).
- 100% line coverage is required. The coverage target enforces this in CI.
- Test file names mirror the source file: `myWidget.cpp` is tested in
  `testMyWidget.cpp`.
- Use `TEST(SuiteName, TestName)` — suite names match the class under test,
  test names describe the specific behaviour being verified
  (`TEST(MyWidget, ReturnsNegativeOneOnError)`).
- Prefer `ASSERT_*` for preconditions that would make subsequent assertions
  meaningless; use `EXPECT_*` everywhere else.

---

## Memory Management

Dynamic memory has its place but should be confined to a program's startup
phase. Prefer stack allocation, `std::array`, and `std::string_view` for
operations on existing data. When heap allocation is necessary:

- Use `std::unique_ptr` for sole ownership.
- Use `std::shared_ptr` only when shared ownership is genuinely required.
- Never use raw `new`/`delete`.
- Size all containers before populating them (`reserve`, `resize`) to avoid
  repeated reallocations.

The clang-tidy `cppcoreguidelines-owning-memory` check enforces these rules.

---

## C++ Standard

C++17 is required. Language extensions (`-fms-extensions`, GNU extensions) are
disabled. Avoid features that differ semantically between compilers even when
technically valid C++17 (e.g., rely on `[[nodiscard]]`, not compiler-specific
`__attribute__((warn_unused_result))`).

---

## Complexity Limits

`.clang-tidy` enforces:

- **Function length**: 74 lines maximum. If a function is growing beyond this,
  it has more than one responsibility — split it.
- **Cognitive complexity**: 25 maximum. Deep nesting and complex control flow
  should be flattened with early returns or helper functions.

---

## Allowed Magic Numbers

The following numeric literals are allowed without a named constant:
`0`, `1`, `2`, `8`, `16`, `32`, `64`, `128`, `255`, `256`, `0.0`, `1.0`.

All other literals must be assigned to a named `constexpr` constant.
