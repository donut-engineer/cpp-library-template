"""Tests for scripts/addLibrary.py — TDD: tests written before implementation."""

import pytest
from pathlib import Path
from addLibrary import derive_names, add_library_command, main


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
# Round 2: add_library_command
# ---------------------------------------------------------------------------

class TestAddLibraryCommand:
    @pytest.fixture
    def root(self, tmp_path):
        (tmp_path / "CMakeLists.txt").write_text("project(cpp-library-template)\n")
        return tmp_path

    def test_creates_library_directory(self, root):
        add_library_command(root, "barBaz")
        assert (root / "libs" / "barBaz").is_dir()

    def test_creates_header_file(self, root):
        add_library_command(root, "barBaz")
        header = root / "libs" / "barBaz" / "include" / "barBaz" / "barBaz.hpp"
        assert header.is_file()
        content = header.read_text()
        assert "namespace barBaz" in content
        assert "class BarBaz" in content

    def test_creates_version_hpp_in(self, root):
        add_library_command(root, "barBaz")
        version_in = root / "libs" / "barBaz" / "include" / "barBaz" / "version.hpp.in"
        assert version_in.is_file()
        assert "BAR_BAZ_VERSION_MAJOR" in version_in.read_text()

    def test_creates_source_file(self, root):
        add_library_command(root, "barBaz")
        src = root / "libs" / "barBaz" / "src" / "barBaz.cpp"
        assert src.is_file()
        assert "barBaz/barBaz.hpp" in src.read_text()

    def test_creates_src_cmake(self, root):
        add_library_command(root, "barBaz")
        cmake = root / "libs" / "barBaz" / "src" / "CMakeLists.txt"
        assert cmake.is_file()
        assert "barBaz.cpp" in cmake.read_text()

    def test_creates_test_file(self, root):
        add_library_command(root, "barBaz")
        test = root / "libs" / "barBaz" / "tests" / "testBarBaz.cpp"
        assert test.is_file()
        content = test.read_text()
        assert "BarBazTest" in content
        assert "#include <gtest/gtest.h>" in content

    def test_creates_tests_cmake(self, root):
        add_library_command(root, "barBaz")
        cmake = root / "libs" / "barBaz" / "tests" / "CMakeLists.txt"
        assert cmake.is_file()
        content = cmake.read_text()
        assert "barBazTests" in content
        assert "GTest::gtest_main" in content

    def test_creates_library_cmake(self, root):
        add_library_command(root, "barBaz")
        cmake = root / "libs" / "barBaz" / "CMakeLists.txt"
        assert cmake.is_file()
        content = cmake.read_text()
        assert "project(barBaz" in content
        assert "bar-baz" in content

    def test_creates_example_file(self, root):
        add_library_command(root, "barBaz")
        example = root / "libs" / "barBaz" / "examples" / "barBazExample.cpp"
        assert example.is_file()
        assert "barBaz/barBaz.hpp" in example.read_text()

    def test_creates_examples_cmake(self, root):
        add_library_command(root, "barBaz")
        cmake = root / "libs" / "barBaz" / "examples" / "CMakeLists.txt"
        assert cmake.is_file()
        content = cmake.read_text()
        assert "barBazExample" in content
        assert "barBazExample.cpp" in content

    def test_creates_readme(self, root):
        add_library_command(root, "barBaz")
        readme = root / "libs" / "barBaz" / "README.md"
        assert readme.is_file()
        content = readme.read_text()
        assert "barBaz" in content
        assert "barBazShared" in content

    def test_creates_docs_placeholder(self, root):
        add_library_command(root, "barBaz")
        assert (root / "libs" / "barBaz" / "docs" / ".gitkeep").is_file()

    def test_updates_root_cmake(self, root):
        add_library_command(root, "barBaz")
        assert "add_subdirectory(libs/barBaz)" in (root / "CMakeLists.txt").read_text()

    def test_does_not_duplicate_subdirectory_entry(self, root):
        cmake = root / "CMakeLists.txt"
        cmake.write_text(cmake.read_text() + "add_subdirectory(libs/barBaz)\n")
        add_library_command(root, "barBaz")
        assert (root / "CMakeLists.txt").read_text().count("add_subdirectory(libs/barBaz)") == 1

    def test_does_not_overwrite_existing_library(self, root):
        add_library_command(root, "barBaz")
        with pytest.raises(RuntimeError, match="already exists"):
            add_library_command(root, "barBaz")

    def test_tests_cmake_named_coverage_target(self, root):
        add_library_command(root, "barBaz")
        cmake = (root / "libs" / "barBaz" / "tests" / "CMakeLists.txt").read_text()
        assert "NAME barBazCoverage" in cmake
        assert "if(NOT TARGET coverage)" not in cmake

    def test_multiple_libraries_unique_coverage_targets(self, root):
        add_library_command(root, "barBaz")
        add_library_command(root, "quxQuux")
        cmake1 = (root / "libs" / "barBaz" / "tests" / "CMakeLists.txt").read_text()
        cmake2 = (root / "libs" / "quxQuux" / "tests" / "CMakeLists.txt").read_text()
        assert "NAME barBazCoverage" in cmake1
        assert "NAME quxQuuxCoverage" in cmake2
        assert "barBazExample.cpp" not in cmake2
        assert "quxQuuxExample.cpp" not in cmake1

    def test_root_cmake_coverage_target_added(self, root):
        add_library_command(root, "barBaz")
        cmake = (root / "CMakeLists.txt").read_text()
        assert "add_custom_target(coverage)" in cmake
        assert "add_custom_target(coverage ALL)" not in cmake
        assert "add_dependencies(coverage barBazCoverage)" in cmake

    def test_root_cmake_coverage_for_second_library(self, root):
        add_library_command(root, "barBaz")
        add_library_command(root, "quxQuux")
        cmake = (root / "CMakeLists.txt").read_text()
        assert "add_dependencies(coverage barBazCoverage)" in cmake
        assert "add_dependencies(coverage quxQuuxCoverage)" in cmake
        assert "add_dependencies(quxQuuxCoverage barBazCoverage)" not in cmake

    def test_subdirectory_before_coverage_block_for_second_library(self, root):
        add_library_command(root, "barBaz")
        add_library_command(root, "quxQuux")
        cmake = (root / "CMakeLists.txt").read_text()
        subdir_idx = cmake.index("add_subdirectory(libs/quxQuux)")
        coverage_idx = cmake.index("if(ENABLE_COVERAGE)")
        assert subdir_idx < coverage_idx

    def test_root_cmake_docs_target_added(self, root):
        add_library_command(root, "barBaz")
        cmake = (root / "CMakeLists.txt").read_text()
        assert "add_custom_target(docs)" in cmake
        assert "add_dependencies(docs barBazDocs)" in cmake

    def test_root_cmake_docs_for_second_library(self, root):
        add_library_command(root, "barBaz")
        add_library_command(root, "quxQuux")
        cmake = (root / "CMakeLists.txt").read_text()
        assert "add_dependencies(docs barBazDocs)" in cmake
        assert "add_dependencies(docs quxQuuxDocs)" in cmake
        assert cmake.count("add_custom_target(docs)") == 1

    def test_docs_dependencies_guarded_by_target_existence(self, root):
        add_library_command(root, "barBaz")
        cmake = (root / "CMakeLists.txt").read_text()
        assert "if(TARGET barBazDocs)" in cmake

    def test_subdirectory_before_docs_block_for_second_library(self, root):
        add_library_command(root, "barBaz")
        add_library_command(root, "quxQuux")
        cmake = (root / "CMakeLists.txt").read_text()
        subdir_idx = cmake.index("add_subdirectory(libs/quxQuux)")
        docs_idx = cmake.index("add_custom_target(docs)")
        assert subdir_idx < docs_idx


# ---------------------------------------------------------------------------
# Round 3: update_workflows
# ---------------------------------------------------------------------------

_FORMAT_YML = """\
      - name: Scaffold libraries
        run: |
          podman run --rm \\
            --volume "${{ github.workspace }}:/workspace:z" \\
            devcontainer:ci \\
            python3 scripts/addLibrary.py --name myLibrary
"""

_LINUX_YML = """\
      - name: Scaffold libraries
        run: |
          podman run --rm \\
            --volume "${{ github.workspace }}:/workspace:z" \\
            devcontainer:ci \\
            python3 scripts/addLibrary.py --name myLibrary

      - name: Build coverage
        run: |
          podman run --rm \\
            --volume "${{ github.workspace }}:/workspace:z" \\
            devcontainer:ci \\
            cmake --build --preset ${{ matrix.preset }} --parallel $(nproc)

      - name: Upload package artifacts
        with:
          path: |
            build/${{ matrix.preset }}/my-library-*.${{ matrix.package_ext }}
"""

_MACOS_YML = """\
      - name: Scaffold libraries
        run: |
          python3 scripts/addLibrary.py --name myLibrary

      - name: Upload package artifacts
        with:
          path: |
            build/${{ matrix.preset }}/my-library-*.${{ matrix.package_ext }}
"""

_DOCS_YML = """\
      - name: Scaffold libraries
        run: |
          podman run --rm \\
            --volume "${{ github.workspace }}:/workspace:z" \\
            devcontainer:ci \\
            python3 scripts/addLibrary.py --name myLibrary

      - name: Generate Documentation
        run: |
          podman run --rm \\
            --volume "${{ github.workspace }}:/workspace:z" \\
            devcontainer:ci \\
            cmake --build build/linux-x64-clang-release --target docs
"""


class TestUpdateWorkflows:
    @pytest.fixture
    def root(self, tmp_path):
        (tmp_path / "CMakeLists.txt").write_text("project(cpp-library-template)\n")
        (tmp_path / ".github" / "workflows").mkdir(parents=True)
        return tmp_path

    def _write(self, root, name, content):
        (root / ".github" / "workflows" / name).write_text(content)

    def _read(self, root, name):
        return (root / ".github" / "workflows" / name).read_text()

    # format.yml
    def test_format_yml_scaffold_added(self, root):
        self._write(root, "format.yml", _FORMAT_YML)
        add_library_command(root, "barBaz")
        content = self._read(root, "format.yml")
        assert "python3 scripts/addLibrary.py --name barBaz" in content
        assert content.index("myLibrary") < content.index("barBaz")

    def test_format_yml_scaffold_is_full_podman_block(self, root):
        self._write(root, "format.yml", _FORMAT_YML)
        add_library_command(root, "barBaz")
        lines = self._read(root, "format.yml").splitlines()
        baz_idx = next(i for i, l in enumerate(lines) if "barBaz" in l and "addLibrary" in l)
        assert "podman run --rm" in lines[baz_idx - 3]

    # linux-ubuntu-24-x64.yml
    def test_linux_yml_scaffold_added(self, root):
        self._write(root, "linux-ubuntu-24-x64.yml", _LINUX_YML)
        add_library_command(root, "barBaz")
        content = self._read(root, "linux-ubuntu-24-x64.yml")
        assert "python3 scripts/addLibrary.py --name barBaz" in content

    def test_linux_yml_coverage_step_needs_no_explicit_target(self, root):
        self._write(root, "linux-ubuntu-24-x64.yml", _LINUX_YML)
        add_library_command(root, "barBaz")
        content = self._read(root, "linux-ubuntu-24-x64.yml")
        assert "--parallel $(nproc)" in content
        assert "--target" not in content.split("cmake --build --preset")[1].split("\n")[0]

    def test_linux_yml_artifact_path_added(self, root):
        self._write(root, "linux-ubuntu-24-x64.yml", _LINUX_YML)
        add_library_command(root, "barBaz")
        content = self._read(root, "linux-ubuntu-24-x64.yml")
        assert "bar-baz-*.${{ matrix.package_ext }}" in content
        assert content.index("my-library-") < content.index("bar-baz-")

    # macos-x64.yml
    def test_macos_yml_scaffold_added(self, root):
        self._write(root, "macos-x64.yml", _MACOS_YML)
        add_library_command(root, "barBaz")
        content = self._read(root, "macos-x64.yml")
        assert "python3 scripts/addLibrary.py --name barBaz" in content
        assert content.index("myLibrary") < content.index("barBaz")

    def test_macos_yml_scaffold_is_simple_line_not_podman(self, root):
        self._write(root, "macos-x64.yml", _MACOS_YML)
        add_library_command(root, "barBaz")
        lines = self._read(root, "macos-x64.yml").splitlines()
        baz_line = next(l for l in lines if "barBaz" in l and "addLibrary" in l)
        assert "podman" not in baz_line

    def test_macos_yml_artifact_path_added(self, root):
        self._write(root, "macos-x64.yml", _MACOS_YML)
        add_library_command(root, "barBaz")
        content = self._read(root, "macos-x64.yml")
        assert "bar-baz-*.${{ matrix.package_ext }}" in content

    # docs.yml
    def test_docs_yml_scaffold_added(self, root):
        self._write(root, "docs.yml", _DOCS_YML)
        add_library_command(root, "barBaz")
        content = self._read(root, "docs.yml")
        assert "python3 scripts/addLibrary.py --name barBaz" in content

    def test_docs_yml_target_line_not_modified(self, root):
        # The docs umbrella target lives in the root CMakeLists.txt, so the
        # workflow always builds the stable '--target docs' and the YAML line
        # must not gain per-library docs target names.
        self._write(root, "docs.yml", _DOCS_YML)
        add_library_command(root, "barBaz")
        content = self._read(root, "docs.yml")
        assert "--target docs" in content
        assert "barBazDocs" not in content

    # Graceful handling
    def test_no_github_dir_does_not_fail(self, root):
        import shutil
        shutil.rmtree(root / ".github")
        add_library_command(root, "barBaz")

    def test_missing_workflow_files_does_not_fail(self, root):
        add_library_command(root, "barBaz")

    def test_format_yml_without_scaffold_marker_unchanged(self, root):
        no_marker = "      - name: Check formatting\n        run: |\n          echo ok\n"
        self._write(root, "format.yml", no_marker)
        add_library_command(root, "barBaz")
        assert self._read(root, "format.yml") == no_marker


# ---------------------------------------------------------------------------
# Round 5: main() CLI entry point
# ---------------------------------------------------------------------------

class TestMain:
    @pytest.fixture
    def root(self, tmp_path):
        (tmp_path / "CMakeLists.txt").write_text("project(cpp-library-template)\n")
        return tmp_path

    def test_main_add_library(self, root, monkeypatch, capsys):
        monkeypatch.chdir(root)
        result = main(["--name", "barBaz"])
        assert result == 0
        assert (root / "libs" / "barBaz").is_dir()
        assert "Created library 'barBaz'" in capsys.readouterr().out
