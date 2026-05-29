# Coding Standards

`.clang-tidy` at the repository root is the source of truth for all enforced standards (naming conventions, static analysis, code complexity).
`.clang-format` at the repository root is the source of truth for code formatting (indentation, spacing, brace placement, line length).

All violations are treated as hard build errors (`WarningsAsErrors: '*'` in `.clang-tidy`).

---

## Naming Conventions

Enforced by `readability-identifier-naming` in `.clang-tidy`.

| Identifier | Convention | Example |
|---|---|---|
| Namespace | `camelCase` | `myLibrary` |
| Class / Struct | `PascalCase` | `MyClass` |
| Enum | `PascalCase` | `ErrorCode` |
| Enum constant | `UPPER_CASE` | `NOT_FOUND` |
| Template parameter | `PascalCase` | `ValueType` |
| Type alias / typedef | `PascalCase` | `ByteBuffer` |
| Function / Method | `camelCase` | `getData()` |
| Variable (all kinds) | `camelCase` | `byteCount` |
| Parameter | `camelCase` | `inputSize` |
| Constant / constexpr | `UPPER_CASE` | `MAX_RETRIES` |
| Macro | `UPPER_CASE` | `MY_LIBRARY_VERSION` |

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

## Dynamic Memory Management

Dynamic memory is permitted but restricted:

- Use dynamic allocation only at **program startup** (initialization phase).
- Avoid heap allocation in steady-state execution paths (interrupt handlers, control loops, real-time loops).
- Prefer stack allocation and `std::array` for fixed-size buffers.
- When dynamic allocation is necessary, use smart pointers (`std::unique_ptr`, `std::shared_ptr`) — raw `new`/`delete` is flagged by `cppcoreguidelines-*`.

---

## Documentation

- All public API symbols (classes, functions, enums, constants) must have Doxygen comments.
- Use `@brief`, `@param`, `@return`, and `@throws` tags where applicable.
- Private implementation details do not require Doxygen comments.
- Doxygen is generated via `cmake --build <preset> --target Docs` and published automatically to GitHub Pages.

---

## Testing Standards

- Test files live in `tests/` and are named `test<TargetName>.cpp` (e.g. `testMyLibrary.cpp`).
- Use GoogleTest (`TEST`, `TEST_F`) for all unit tests.
- Each test case covers one logical behavior — avoid multi-assertion tests for unrelated behavior.
- Test names follow `PascalCase` (e.g. `TEST(MyClassTest, ReturnsZeroOnEmptyInput)`).
- All tests must pass before merging; CI runs the full suite via CTest.
