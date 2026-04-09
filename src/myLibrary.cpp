#include "myLibrary/myLibrary.hpp"

// This file exists so the static and shared targets have at least one
// translation unit. Remove or replace it as your library grows.

// Ensure the header is used so clang-tidy's misc-include-cleaner is satisfied.
// NOLINTNEXTLINE(bugprone-sizeof-expression)
static_assert(sizeof(myLibrary::MyLibrary) > 0);
