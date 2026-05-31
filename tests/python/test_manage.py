"""Tests for scripts/manage.py — strict TDD: tests written before implementation."""

import pytest
from pathlib import Path
from manage import (
    derive_names,
    init_command,
    add_library_command,
    _is_text_file,
    _replace_in_file,
    _make_substitution_map,
    _PLACEHOLDER,
    main,
)


# ---------------------------------------------------------------------------
# Round 1: derive_names — pure function, no I/O
# ---------------------------------------------------------------------------

class TestDeriveNames:
    def test_camel_input(self):
        n = derive_names("myLibrary")
        assert n.camel == "myLibrary"
        assert n.pascal == "MyLibrary"
        assert n.kebab == "my-library"
        assert n.upper == "MY_LIBRARY"

    def test_pascal_input(self):
        n = derive_names("MyLibrary")
        assert n.camel == "myLibrary"
        assert n.pascal == "MyLibrary"
        assert n.kebab == "my-library"
        assert n.upper == "MY_LIBRARY"

    def test_kebab_input(self):
        n = derive_names("my-library")
        assert n.camel == "myLibrary"
        assert n.pascal == "MyLibrary"
        assert n.kebab == "my-library"
        assert n.upper == "MY_LIBRARY"

    def test_single_word_lowercase(self):
        n = derive_names("foo")
        assert n.camel == "foo"
        assert n.pascal == "Foo"
        assert n.kebab == "foo"
        assert n.upper == "FOO"

    def test_single_word_uppercase(self):
        n = derive_names("FOO")
        assert n.camel == "foo"
        assert n.pascal == "Foo"
        assert n.kebab == "foo"
        assert n.upper == "FOO"

    def test_three_word_camel(self):
        n = derive_names("myAwesomeLib")
        assert n.camel == "myAwesomeLib"
        assert n.pascal == "MyAwesomeLib"
        assert n.kebab == "my-awesome-lib"
        assert n.upper == "MY_AWESOME_LIB"


# ---------------------------------------------------------------------------
# Helpers: build a minimal template tree in a tmp directory
# ---------------------------------------------------------------------------

PLACEHOLDER_CAMEL = "myLibrary"
PLACEHOLDER_PASCAL = "MyLibrary"
PLACEHOLDER_KEBAB = "my-library"
PLACEHOLDER_UPPER = "MY_LIBRARY"


def _build_template(root: Path) -> None:
    """Create a minimal replica of the template structure under root."""
    lib = root / "libs" / PLACEHOLDER_CAMEL

    # Root CMakeLists.txt
    (root / "CMakeLists.txt").write_text(
        f"project(cpp-library-template)\n"
        f"add_subdirectory(libs/{PLACEHOLDER_CAMEL})\n"
    )

    # Library root CMakeLists.txt
    (lib).mkdir(parents=True)
    (lib / "CMakeLists.txt").write_text(
        f'project({PLACEHOLDER_CAMEL}\n'
        f'    VERSION 1.0.1\n'
        f'    LANGUAGES CXX\n'
        f')\n'
        f'add_custom_target({PLACEHOLDER_CAMEL}_generate_version ALL\n'
        f'    TEMPLATE ${{CMAKE_CURRENT_SOURCE_DIR}}/include/{PLACEHOLDER_CAMEL}/version.hpp.in\n'
        f'    OUTPUT ${{CMAKE_CURRENT_SOURCE_DIR}}/include/{PLACEHOLDER_CAMEL}/version.hpp\n'
        f')\n'
        f'include(config-template)\n'
        f'generate_config_template(PACKAGE_NAME "{PLACEHOLDER_KEBAB}")\n'
        f'include(install-rules)\n'
        f'library_install_rules(\n'
        f'    PACKAGE_NAME "{PLACEHOLDER_KEBAB}"\n'
        f'    STATIC_TARGET {PLACEHOLDER_CAMEL}\n'
        f'    SHARED_TARGET {PLACEHOLDER_CAMEL}Shared\n'
        f'    INTERFACE_TARGET {PLACEHOLDER_CAMEL}Interface\n'
        f')\n'
        f'library_package_rules(\n'
        f'    PACKAGE_NAME "{PLACEHOLDER_KEBAB}-${{_compiler_tag}}"\n'
        f'    DESCRIPTION "{PLACEHOLDER_PASCAL} C++ Library"\n'
        f')\n'
    )

    # Include directory
    inc = lib / "include" / PLACEHOLDER_CAMEL
    inc.mkdir(parents=True)
    (inc / f"{PLACEHOLDER_CAMEL}.hpp").write_text(
        f"#pragma once\n"
        f"namespace {PLACEHOLDER_CAMEL} {{\n"
        f"class {PLACEHOLDER_PASCAL} {{}};\n"
        f"}} // namespace {PLACEHOLDER_CAMEL}\n"
    )
    (inc / "version.hpp.in").write_text(
        f"#define {PLACEHOLDER_UPPER}_VERSION_MAJOR @VERSION_MAJOR@\n"
        f"#define {PLACEHOLDER_UPPER}_VERSION_MINOR @VERSION_MINOR@\n"
    )

    # src directory
    src = lib / "src"
    src.mkdir()
    (src / "CMakeLists.txt").write_text(
        f"set(sources {PLACEHOLDER_CAMEL}.cpp)\n"
        f"add_library({PLACEHOLDER_CAMEL} STATIC ${{sources}})\n"
        f"add_library({PLACEHOLDER_CAMEL}Shared SHARED ${{sources}})\n"
        f"add_library({PLACEHOLDER_CAMEL}Interface INTERFACE)\n"
        f"add_dependencies({PLACEHOLDER_CAMEL} {PLACEHOLDER_CAMEL}_generate_version)\n"
    )
    (src / f"{PLACEHOLDER_CAMEL}.cpp").write_text(
        f'#include "{PLACEHOLDER_CAMEL}/{PLACEHOLDER_CAMEL}.hpp"\n'
        f"static_assert(sizeof({PLACEHOLDER_CAMEL}::{PLACEHOLDER_PASCAL}) > 0);\n"
    )

    # tests directory
    tests = lib / "tests"
    tests.mkdir()
    (tests / "CMakeLists.txt").write_text(
        f"add_executable({PLACEHOLDER_CAMEL}Tests test{PLACEHOLDER_PASCAL}.cpp)\n"
        f"target_link_libraries({PLACEHOLDER_CAMEL}Tests PRIVATE {PLACEHOLDER_CAMEL} GTest::gtest_main)\n"
    )
    (tests / f"test{PLACEHOLDER_PASCAL}.cpp").write_text(
        f'#include "{PLACEHOLDER_CAMEL}/{PLACEHOLDER_CAMEL}.hpp"\n'
        f"#include <gtest/gtest.h>\n"
        f"namespace {PLACEHOLDER_CAMEL} {{\n"
        f"TEST({PLACEHOLDER_PASCAL}Test, Placeholder) {{ SUCCEED(); }}\n"
        f"}} // namespace {PLACEHOLDER_CAMEL}\n"
    )

    # examples directory
    examples = lib / "examples"
    examples.mkdir()
    (examples / "CMakeLists.txt").write_text(
        f"add_executable(example example.cpp)\n"
        f"target_link_libraries(example PRIVATE {PLACEHOLDER_CAMEL})\n"
    )
    (examples / "example.cpp").write_text(
        f'#include "{PLACEHOLDER_CAMEL}/{PLACEHOLDER_CAMEL}.hpp"\n'
        f"auto main() -> int {{\n"
        f"    const {PLACEHOLDER_CAMEL}::{PLACEHOLDER_PASCAL} LIB;\n"
        f"    return 0;\n"
        f"}}\n"
    )


# ---------------------------------------------------------------------------
# Round 2: init_command
# ---------------------------------------------------------------------------

class TestInitCommand:
    @pytest.fixture
    def template(self, tmp_path):
        _build_template(tmp_path)
        return tmp_path

    def test_renames_library_directory(self, template):
        init_command(template, "fooBar")
        assert (template / "libs" / "fooBar").is_dir()
        assert not (template / "libs" / "myLibrary").exists()

    def test_renames_include_directory(self, template):
        init_command(template, "fooBar")
        assert (template / "libs" / "fooBar" / "include" / "fooBar").is_dir()
        assert not (template / "libs" / "fooBar" / "include" / "myLibrary").exists()

    def test_renames_header_file(self, template):
        init_command(template, "fooBar")
        assert (template / "libs" / "fooBar" / "include" / "fooBar" / "fooBar.hpp").is_file()

    def test_renames_source_file(self, template):
        init_command(template, "fooBar")
        assert (template / "libs" / "fooBar" / "src" / "fooBar.cpp").is_file()
        assert not (template / "libs" / "fooBar" / "src" / "myLibrary.cpp").exists()

    def test_renames_test_file(self, template):
        init_command(template, "fooBar")
        assert (template / "libs" / "fooBar" / "tests" / "testFooBar.cpp").is_file()
        assert not (template / "libs" / "fooBar" / "tests" / "testMyLibrary.cpp").exists()

    def test_replaces_content_in_library_cmake(self, template):
        init_command(template, "fooBar")
        content = (template / "libs" / "fooBar" / "CMakeLists.txt").read_text()
        assert "fooBar" in content
        assert "myLibrary" not in content

    def test_replaces_all_four_patterns(self, template):
        init_command(template, "fooBar")
        # CMakeLists.txt holds camel, kebab, and pascal variants
        lib_cmake = (template / "libs" / "fooBar" / "CMakeLists.txt").read_text()
        assert "fooBar" in lib_cmake        # camel
        assert "foo-bar" in lib_cmake       # kebab
        assert "FooBar" in lib_cmake        # pascal
        assert "myLibrary" not in lib_cmake
        assert "my-library" not in lib_cmake
        assert "MyLibrary" not in lib_cmake
        # version.hpp.in is the canonical home of the upper-snake macro prefix
        version_in = (
            template / "libs" / "fooBar" / "include" / "fooBar" / "version.hpp.in"
        ).read_text()
        assert "FOO_BAR" in version_in      # upper
        assert "MY_LIBRARY" not in version_in

    def test_replaces_content_in_root_cmake(self, template):
        init_command(template, "fooBar")
        content = (template / "CMakeLists.txt").read_text()
        assert "libs/fooBar" in content
        assert "libs/myLibrary" not in content

    def test_updates_version(self, template):
        init_command(template, "fooBar", version="2.3.4")
        content = (template / "libs" / "fooBar" / "CMakeLists.txt").read_text()
        assert "2.3.4" in content
        assert "1.0.1" not in content

    def test_dry_run_makes_no_changes(self, template):
        init_command(template, "fooBar", dry_run=True)
        assert (template / "libs" / "myLibrary").is_dir()
        assert not (template / "libs" / "fooBar").exists()

    def test_rejects_duplicate_run(self, template):
        init_command(template, "fooBar")
        with pytest.raises(RuntimeError, match="already initialized"):
            init_command(template, "fooBar")

    def test_rejects_placeholder_name(self, template):
        with pytest.raises(ValueError, match="resolves to the placeholder name"):
            init_command(template, "myLibrary")

    def test_version_hpp_in_content_replaced(self, template):
        init_command(template, "fooBar")
        content = (
            template / "libs" / "fooBar" / "include" / "fooBar" / "version.hpp.in"
        ).read_text()
        assert "FOO_BAR" in content
        assert "MY_LIBRARY" not in content


# ---------------------------------------------------------------------------
# Round 3: add_library_command
# ---------------------------------------------------------------------------

class TestAddLibraryCommand:
    @pytest.fixture
    def initialized(self, tmp_path):
        _build_template(tmp_path)
        init_command(tmp_path, "fooBar")
        return tmp_path

    def test_creates_library_directory(self, initialized):
        add_library_command(initialized, "barBaz")
        assert (initialized / "libs" / "barBaz").is_dir()

    def test_creates_header_file(self, initialized):
        add_library_command(initialized, "barBaz")
        header = initialized / "libs" / "barBaz" / "include" / "barBaz" / "barBaz.hpp"
        assert header.is_file()
        content = header.read_text()
        assert "namespace barBaz" in content
        assert "class BarBaz" in content

    def test_creates_source_file(self, initialized):
        add_library_command(initialized, "barBaz")
        src = initialized / "libs" / "barBaz" / "src" / "barBaz.cpp"
        assert src.is_file()
        content = src.read_text()
        assert "barBaz/barBaz.hpp" in content

    def test_creates_test_file(self, initialized):
        add_library_command(initialized, "barBaz")
        test = initialized / "libs" / "barBaz" / "tests" / "testBarBaz.cpp"
        assert test.is_file()
        content = test.read_text()
        assert "BarBazTest" in content

    def test_creates_library_cmake(self, initialized):
        add_library_command(initialized, "barBaz")
        cmake = initialized / "libs" / "barBaz" / "CMakeLists.txt"
        assert cmake.is_file()
        content = cmake.read_text()
        assert "project(barBaz" in content
        assert "bar-baz" in content

    def test_creates_src_cmake(self, initialized):
        add_library_command(initialized, "barBaz")
        cmake = initialized / "libs" / "barBaz" / "src" / "CMakeLists.txt"
        assert cmake.is_file()
        content = cmake.read_text()
        assert "barBaz.cpp" in content

    def test_creates_tests_cmake(self, initialized):
        add_library_command(initialized, "barBaz")
        cmake = initialized / "libs" / "barBaz" / "tests" / "CMakeLists.txt"
        assert cmake.is_file()
        content = cmake.read_text()
        assert "barBazTests" in content

    def test_creates_version_hpp_in(self, initialized):
        add_library_command(initialized, "barBaz")
        version_in = (
            initialized / "libs" / "barBaz" / "include" / "barBaz" / "version.hpp.in"
        )
        assert version_in.is_file()
        content = version_in.read_text()
        assert "BAR_BAZ_VERSION_MAJOR" in content

    def test_updates_root_cmake(self, initialized):
        add_library_command(initialized, "barBaz")
        content = (initialized / "CMakeLists.txt").read_text()
        assert "add_subdirectory(libs/barBaz)" in content

    def test_does_not_overwrite_existing_library(self, initialized):
        add_library_command(initialized, "barBaz")
        with pytest.raises(RuntimeError, match="already exists"):
            add_library_command(initialized, "barBaz")

    def test_rejects_placeholder_name(self, initialized):
        with pytest.raises(ValueError, match="placeholder"):
            add_library_command(initialized, "myLibrary")


# ---------------------------------------------------------------------------
# Round 4: helpers and CLI entry point
# ---------------------------------------------------------------------------

class TestIsTextFile:
    def test_returns_true_for_text_file(self, tmp_path):
        f = tmp_path / "hello.txt"
        f.write_text("hello world", encoding="utf-8")
        assert _is_text_file(f) is True

    def test_returns_false_for_binary_file(self, tmp_path):
        f = tmp_path / "binary.bin"
        f.write_bytes(b"\x80\x81\x82\x83")  # invalid UTF-8 sequence
        assert _is_text_file(f) is False


class TestReplaceInFile:
    def test_returns_false_when_no_change(self, tmp_path):
        f = tmp_path / "unchanged.txt"
        f.write_text("no placeholder here", encoding="utf-8")
        mapping = _make_substitution_map(_PLACEHOLDER, derive_names("fooBar"))
        assert _replace_in_file(f, mapping) is False
        assert f.read_text(encoding="utf-8") == "no placeholder here"


class TestMain:
    @pytest.fixture
    def template(self, tmp_path):
        _build_template(tmp_path)
        return tmp_path

    def test_main_init(self, template, monkeypatch, capsys):
        monkeypatch.chdir(template)
        result = main(["init", "--name", "fooBar"])
        assert result == 0
        assert (template / "libs" / "fooBar").is_dir()
        assert "Initialized library 'fooBar'" in capsys.readouterr().out

    def test_main_add_library(self, template, monkeypatch, capsys):
        monkeypatch.chdir(template)
        main(["init", "--name", "fooBar"])
        capsys.readouterr()  # clear init output
        result = main(["add-library", "--name", "barBaz"])
        assert result == 0
        assert (template / "libs" / "barBaz").is_dir()
        assert "Created library 'barBaz'" in capsys.readouterr().out
