"""TDD suite for tools/add_library.py.

Organized by the red-green-refactor cycles in the implementation plan:
  1. name derivation        2. root CMake editing      3. content rendering
  4. generation into a tree 5. safety / idempotency    6. clang-format gate
"""

import shutil
import subprocess
from pathlib import Path

import pytest

import add_library as al

REPO_ROOT = Path(__file__).resolve().parents[2]


def seed_root(tmp_path: Path, libs=()) -> Path:
    """Create a minimal repo root with the managed marker block."""
    block = "\n".join(f"add_subdirectory(libs/{name})" for name in libs)
    body = "cmake_minimum_required(VERSION 3.25)\nproject(cppLibraries LANGUAGES CXX)\n\n"
    root = tmp_path / "CMakeLists.txt"
    root.write_text(
        body
        + al.BEGIN_MARKER
        + "\n"
        + (block + "\n" if block else "")
        + al.END_MARKER
        + "\n"
    )
    (tmp_path / "libs").mkdir(exist_ok=True)
    return tmp_path


# --------------------------------------------------------------------------
# Cycle 1: name derivation
# --------------------------------------------------------------------------

@pytest.mark.parametrize(
    "raw",
    ["myLibrary", "MyLibrary", "my-library", "MY_LIBRARY", "my_library"],
)
def test_all_casings_collapse_to_same_forms(raw):
    n = al.derive_names(raw)
    assert n.words == ["my", "library"]
    assert n.camel == "myLibrary"
    assert n.pascal == "MyLibrary"
    assert n.kebab == "my-library"
    assert n.upper == "MY_LIBRARY_"  # trailing underscore is intentional


def test_single_word():
    n = al.derive_names("json")
    assert n.camel == "json"
    assert n.pascal == "Json"
    assert n.kebab == "json"
    assert n.upper == "JSON_"


def test_acronym_run():
    assert al.split_words("myHTTPServer") == ["my", "http", "server"]
    n = al.derive_names("myHTTPServer")
    assert n.camel == "myHttpServer"
    assert n.pascal == "MyHttpServer"


def test_digits_stay_attached():
    n = al.derive_names("base64")
    assert n.words == ["base64"]
    assert n.camel == "base64"
    assert n.pascal == "Base64"
    assert n.upper == "BASE64_"


@pytest.mark.parametrize("bad", ["", "   ", "9lives", "my lib", "my/lib", "my.lib", "my--lib", "lib-"])
def test_validate_rejects_bad_names(bad):
    with pytest.raises(ValueError):
        al.validate_name(bad)


# --------------------------------------------------------------------------
# Cycle 2: root CMake editing
# --------------------------------------------------------------------------

def wrap(*lines):
    inner = "".join(line + "\n" for line in lines)
    return al.BEGIN_MARKER + "\n" + inner + al.END_MARKER + "\n"


def test_insert_into_empty_block():
    out = al.insert_subdirectory(wrap(), "foo")
    assert "add_subdirectory(libs/foo)" in out


def test_insert_is_alphabetical():
    out = al.insert_subdirectory(wrap("add_subdirectory(libs/myLibrary)"), "mathUtils")
    lines = [l for l in out.splitlines() if l.startswith("add_subdirectory")]
    assert lines == [
        "add_subdirectory(libs/mathUtils)",
        "add_subdirectory(libs/myLibrary)",
    ]


def test_insert_twice_is_idempotent():
    once = al.insert_subdirectory(wrap(), "foo")
    twice = al.insert_subdirectory(once, "foo")
    assert once == twice
    assert twice.count("add_subdirectory(libs/foo)") == 1


def test_insert_without_markers_raises():
    with pytest.raises(ValueError):
        al.insert_subdirectory("project(x)\n", "foo")


# --------------------------------------------------------------------------
# Cycle 3: content rendering
# --------------------------------------------------------------------------

def test_render_header():
    out = al.render_header(al.derive_names("myLibrary"))
    assert "#pragma once" in out
    assert "namespace myLibrary {" in out
    assert "class MyLibrary {" in out


def test_render_version_in_macro_prefix():
    out = al.render_version_in(al.derive_names("myLibrary"))
    assert "#define MY_LIBRARY_VERSION_MAJOR @VERSION_MAJOR@" in out
    assert '#define MY_LIBRARY_VERSION_FULL "@VERSION_FULL@"' in out


def test_render_cmake():
    n = al.derive_names("myLibrary")
    out = al.render_library_cmake(n, version="0.1.0")
    assert "project(myLibrary" in out
    assert "VERSION 0.1.0" in out
    assert "add_library(myLibrary STATIC" in out
    assert "add_library(myLibraryShared SHARED" in out
    assert "add_library(myLibraryInterface INTERFACE)" in out
    assert "generate_version_myLibrary" in out
    assert 'PACKAGE_NAME "my-library"' in out
    # CMake variable references must survive substitution intact
    assert "${CMAKE_CURRENT_SOURCE_DIR}" in out
    assert "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>" in out
    assert "$" not in out.replace("${", "").replace("$<", "")  # no stray $ tokens left


# --------------------------------------------------------------------------
# Cycle 4: generation into a tree
# --------------------------------------------------------------------------

def test_generate_creates_expected_tree(tmp_path):
    root = seed_root(tmp_path)
    assert al.main(["foo", "--repo-root", str(root)]) == 0
    base = root / "libs" / "foo"
    assert (base / "CMakeLists.txt").is_file()
    assert (base / "include" / "foo" / "foo.hpp").is_file()
    assert (base / "include" / "foo" / "version.hpp.in").is_file()
    assert (base / "src" / "foo.cpp").is_file()
    assert (base / "tests" / "testFoo.cpp").is_file()
    assert (base / "examples" / "example.cpp").is_file()
    assert "add_subdirectory(libs/foo)" in (root / "CMakeLists.txt").read_text()


def test_generated_content_is_substituted(tmp_path):
    root = seed_root(tmp_path)
    al.main(["mathUtils", "--repo-root", str(root)])
    hpp = (root / "libs" / "mathUtils" / "include" / "mathUtils" / "mathUtils.hpp").read_text()
    assert "namespace mathUtils {" in hpp
    assert "class MathUtils {" in hpp


def test_no_examples_flag_skips_example(tmp_path):
    root = seed_root(tmp_path)
    al.main(["foo", "--repo-root", str(root), "--no-examples"])
    assert not (root / "libs" / "foo" / "examples").exists()
    assert (root / "libs" / "foo" / "src" / "foo.cpp").is_file()


# --------------------------------------------------------------------------
# Cycle 5: safety / idempotency
# --------------------------------------------------------------------------

def test_existing_library_raises_and_leaves_root_untouched(tmp_path):
    root = seed_root(tmp_path)
    (root / "libs" / "foo").mkdir(parents=True)
    before = (root / "CMakeLists.txt").read_text()
    with pytest.raises(FileExistsError):
        al.add_library(root, "foo")
    assert (root / "CMakeLists.txt").read_text() == before


def test_run_multiple_libraries(tmp_path):
    root = seed_root(tmp_path)
    al.add_library(root, "foo")
    al.add_library(root, "bar")
    with pytest.raises(FileExistsError):
        al.add_library(root, "foo")
    text = (root / "CMakeLists.txt").read_text()
    assert text.count("add_subdirectory(libs/foo)") == 1
    assert text.count("add_subdirectory(libs/bar)") == 1
    libs = [l for l in text.splitlines() if l.startswith("add_subdirectory")]
    assert libs == sorted(libs)


def test_dry_run_writes_nothing(tmp_path):
    root = seed_root(tmp_path)
    before = (root / "CMakeLists.txt").read_text()
    al.add_library(root, "foo", dry_run=True)
    assert not (root / "libs" / "foo").exists()
    assert (root / "CMakeLists.txt").read_text() == before


def test_render_failure_leaves_no_partial_tree(tmp_path, monkeypatch):
    root = seed_root(tmp_path)

    def boom(*_a, **_k):
        raise RuntimeError("render exploded")

    monkeypatch.setattr(al, "render_source", boom)
    with pytest.raises(RuntimeError):
        al.add_library(root, "foo")
    assert not (root / "libs" / "foo").exists()
    assert "add_subdirectory(libs/foo)" not in (root / "CMakeLists.txt").read_text()


def test_missing_markers_writes_nothing(tmp_path):
    (tmp_path / "CMakeLists.txt").write_text("project(x)\n")
    with pytest.raises(ValueError):
        al.add_library(tmp_path, "foo")
    assert not (tmp_path / "libs" / "foo").exists()


# --------------------------------------------------------------------------
# Cycle 6: clang-format gate (integration; skipped if the tool is absent)
# --------------------------------------------------------------------------

@pytest.mark.skipif(shutil.which("clang-format-18") is None, reason="clang-format-18 not installed")
def test_generated_cpp_is_clang_format_clean(tmp_path):
    root = seed_root(tmp_path)
    shutil.copy(REPO_ROOT / ".clang-format", root / ".clang-format")
    al.add_library(root, "sampleLibrary")
    sources = list((root / "libs").rglob("*.cpp")) + list((root / "libs").rglob("*.hpp"))
    assert sources
    result = subprocess.run(
        ["clang-format-18", "--dry-run", "--Werror", *map(str, sources)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
