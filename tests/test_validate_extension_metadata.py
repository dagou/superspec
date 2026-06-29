"""Unit tests for scripts/validate-extension-metadata.py.

Tests cover all five validation rules and the helper functions:
  - extract_extension_id: regex-based YAML field extraction
  - fail: error reporting with sys.exit
  - main: namespace validation, stale-reference detection, README slug checks
"""

from __future__ import annotations

import importlib
import importlib.util
import os
import sys
import textwrap
from pathlib import Path
from unittest.mock import patch

import pytest

# ---------------------------------------------------------------------------
# Import the validation module from scripts/ (not a package).
# ---------------------------------------------------------------------------
_REPO_ROOT = Path(__file__).resolve().parents[1]
_SCRIPT = _REPO_ROOT / "scripts" / "validate-extension-metadata.py"

spec = importlib.util.spec_from_file_location("validate_ext", _SCRIPT)
validate_ext = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validate_ext)

extract_extension_id = validate_ext.extract_extension_id
fail = validate_ext.fail


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

# Minimal valid extension.yml content that satisfies all rules.
VALID_MANIFEST = textwrap.dedent("""\
    schema_version: "1.0"
    extension:
      id: "superspec"
      name: "Test Extension"
    provides:
      commands:
        - name: "speckit.superspec.status"
          file: "commands/status.md"
        - name: "speckit.superspec.brainstorm"
          file: "commands/brainstorm.md"
    hooks:
      after_tasks:
        command: "speckit.superspec.tasks"
      before_implement:
        command: "speckit.superspec.execute"
      after_implement:
        command: "speckit.superspec.review"
""")

# README content that satisfies rules 3-5.
VALID_README = textwrap.dedent("""\
    # Test Extension

    ## Installation

    ```bash
    specify extension add superspec
    ```

    ### From Source

    ```bash
    specify extension add ./superspec --dev
    ```

    Use `/speckit.superspec.status` to check progress.
""")

# Minimal valid content for checked doc files (no stale references).
VALID_DOC = "# Doc\n\nSome content about speckit.superspec.status.\n"


def _make_project(tmp_path: Path, manifest: str, readme: str, docs: dict[str, str] | None = None):
    """Scaffold a minimal project tree for validation.

    Creates extension.yml, README.md, and every doc file that main() scans.
    Returns the project root path.
    """
    root = tmp_path / "project"
    root.mkdir()

    (root / "extension.yml").write_text(manifest, encoding="utf-8")
    (root / "README.md").write_text(readme, encoding="utf-8")

    # Default stubs for every doc file main() checks.
    default_docs = {
        "README_zh.md": VALID_DOC,
        "SKILL.md": VALID_DOC,
        "references/superpowers-bridge.md": VALID_DOC,
        "references/workflow-guide.md": VALID_DOC,
        "examples/sample-workflow.md": VALID_DOC,
        "templates/constitution-template.md": VALID_DOC,
        "templates/spec-template.md": VALID_DOC,
        "templates/plan-template.md": VALID_DOC,
        "templates/tasks-template.md": VALID_DOC,
        "templates/checklist-template.md": VALID_DOC,
    }
    if docs:
        default_docs.update(docs)

    for rel_path, content in default_docs.items():
        p = root / rel_path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    return root


def _run_main(root: Path):
    """Run validate_ext.main() with ROOT patched to *root*."""
    with patch.object(validate_ext, "ROOT", root):
        validate_ext.main()


# =========================================================================
# Tests for extract_extension_id
# =========================================================================

class TestExtractExtensionId:
    """Tests for the extract_extension_id helper."""

    def test_unquoted_id(self):
        manifest = "extension:\n  id: superspec\n"
        assert extract_extension_id(manifest) == "superspec"

    def test_double_quoted_id(self):
        manifest = 'extension:\n  id: "superspec"\n'
        assert extract_extension_id(manifest) == "superspec"

    def test_single_quoted_id(self):
        manifest = "extension:\n  id: 'superspec'\n"
        assert extract_extension_id(manifest) == "superspec"

    def test_id_with_hyphens(self):
        manifest = "extension:\n  id: my-cool-ext\n"
        assert extract_extension_id(manifest) == "my-cool-ext"

    def test_id_with_underscores(self):
        manifest = "extension:\n  id: my_cool_ext\n"
        assert extract_extension_id(manifest) == "my_cool_ext"

    def test_id_with_digits(self):
        manifest = "extension:\n  id: ext42\n"
        assert extract_extension_id(manifest) == "ext42"

    def test_id_after_other_fields(self):
        manifest = textwrap.dedent("""\
            extension:
              name: "My Extension"
              id: superspec
              version: "1.0.0"
        """)
        assert extract_extension_id(manifest) == "superspec"

    def test_missing_id_exits(self):
        manifest = "extension:\n  name: foo\n"
        with pytest.raises(SystemExit):
            extract_extension_id(manifest)

    def test_no_extension_block_exits(self):
        manifest = "something_else:\n  id: foo\n"
        with pytest.raises(SystemExit):
            extract_extension_id(manifest)

    def test_empty_string_exits(self):
        with pytest.raises(SystemExit):
            extract_extension_id("")


# =========================================================================
# Tests for fail()
# =========================================================================

class TestFail:
    """Tests for the fail() helper."""

    def test_exits_with_code_1(self):
        with pytest.raises(SystemExit) as exc_info:
            fail("something went wrong")
        assert exc_info.value.code == 1

    def test_prints_fail_prefix(self, capsys):
        with pytest.raises(SystemExit):
            fail("bad thing happened")
        assert "FAIL: bad thing happened" in capsys.readouterr().out


# =========================================================================
# Tests for main() — Rule 1: no provides.hooks
# =========================================================================

class TestRule1ProvidesHooks:
    """Rule 1: extension.yml must NOT declare hooks under provides.hooks."""

    def test_provides_hooks_section_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              commands:
                - name: "speckit.superspec.status"
              hooks:
                after_tasks:
                  command: "speckit.superspec.tasks"
            hooks:
              after_tasks:
                command: "speckit.superspec.tasks"
              before_implement:
                command: "speckit.superspec.execute"
              after_implement:
                command: "speckit.superspec.review"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)


# =========================================================================
# Tests for main() — Rule 2: top-level hooks required
# =========================================================================

class TestRule2TopLevelHooks:
    """Rule 2: extension.yml must declare top-level hooks."""

    def test_missing_top_level_hooks_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              commands:
                - name: "speckit.superspec.status"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)


# =========================================================================
# Tests for main() — Rule 3: command namespace
# =========================================================================

class TestRule3CommandNamespace:
    """Rule 3: provides.commands[].name must use speckit.<ext_id>.* namespace."""

    def test_wrong_namespace_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              commands:
                - name: "speckit.other.status"
            hooks:
              after_tasks:
                command: "speckit.superspec.tasks"
              before_implement:
                command: "speckit.superspec.execute"
              after_implement:
                command: "speckit.superspec.review"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_no_command_entries_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              templates:
                - file: "templates/foo.md"
            hooks:
              after_tasks:
                command: "speckit.superspec.tasks"
              before_implement:
                command: "speckit.superspec.execute"
              after_implement:
                command: "speckit.superspec.review"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_mixed_valid_invalid_commands_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              commands:
                - name: "speckit.superspec.status"
                - name: "speckit.wrong.brainstorm"
            hooks:
              after_tasks:
                command: "speckit.superspec.tasks"
              before_implement:
                command: "speckit.superspec.execute"
              after_implement:
                command: "speckit.superspec.review"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)


# =========================================================================
# Tests for main() — Rule 4: hook command namespace
# =========================================================================

class TestRule4HookNamespace:
    """Rule 4: hook commands must use speckit.<ext_id>.* namespace."""

    def test_hook_wrong_namespace_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              commands:
                - name: "speckit.superspec.status"
            hooks:
              after_tasks:
                command: "speckit.superspec.tasks"
              before_implement:
                command: "speckit.other.execute"
              after_implement:
                command: "speckit.superspec.review"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_missing_after_tasks_hook_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              commands:
                - name: "speckit.superspec.status"
            hooks:
              before_implement:
                command: "speckit.superspec.execute"
              after_implement:
                command: "speckit.superspec.review"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_missing_before_implement_hook_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              commands:
                - name: "speckit.superspec.status"
            hooks:
              after_tasks:
                command: "speckit.superspec.tasks"
              after_implement:
                command: "speckit.superspec.review"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_missing_after_implement_hook_fails(self, tmp_path):
        bad_manifest = textwrap.dedent("""\
            extension:
              id: "superspec"
            provides:
              commands:
                - name: "speckit.superspec.status"
            hooks:
              after_tasks:
                command: "speckit.superspec.tasks"
              before_implement:
                command: "speckit.superspec.execute"
        """)
        root = _make_project(tmp_path, bad_manifest, VALID_README)
        with pytest.raises(SystemExit):
            _run_main(root)


# =========================================================================
# Tests for main() — Rule 5: stale /superspec.* references in docs
# =========================================================================

class TestRule5StaleReferences:
    """Rule 5: docs must not contain stale '/superspec.*' command references."""

    def test_stale_superspec_ref_in_readme_fails(self, tmp_path):
        bad_readme = VALID_README + "\nUse /superspec.status to check.\n"
        root = _make_project(tmp_path, VALID_MANIFEST, bad_readme)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_stale_superspec_ref_in_skill_md_fails(self, tmp_path):
        root = _make_project(
            tmp_path, VALID_MANIFEST, VALID_README,
            docs={"SKILL.md": "Run /superspec.brainstorm to explore.\n"},
        )
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_stale_superspec_ref_in_template_fails(self, tmp_path):
        root = _make_project(
            tmp_path, VALID_MANIFEST, VALID_README,
            docs={"templates/spec-template.md": "See /superspec.execute.\n"},
        )
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_no_stale_refs_passes(self, tmp_path):
        """Valid docs with /speckit.superspec.* instead of /superspec.* pass."""
        root = _make_project(tmp_path, VALID_MANIFEST, VALID_README)
        _run_main(root)  # should not raise


# =========================================================================
# Tests for main() — Rule 6: legacy speckit.superpowers.* namespace
# =========================================================================

class TestRule6LegacyNamespace:
    """Rule 6: docs must not reference old speckit.superpowers.* namespace."""

    def test_legacy_namespace_in_doc_fails(self, tmp_path):
        root = _make_project(
            tmp_path, VALID_MANIFEST, VALID_README,
            docs={"SKILL.md": "Use speckit.superpowers.brainstorm to explore.\n"},
        )
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_legacy_namespace_in_readme_zh_fails(self, tmp_path):
        root = _make_project(
            tmp_path, VALID_MANIFEST, VALID_README,
            docs={"README_zh.md": "speckit.superpowers.status shows progress.\n"},
        )
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_current_namespace_passes(self, tmp_path):
        """speckit.superspec.* is the correct namespace and should not fail."""
        good_doc = "Use speckit.superspec.brainstorm to explore.\n"
        root = _make_project(
            tmp_path, VALID_MANIFEST, VALID_README,
            docs={"SKILL.md": good_doc},
        )
        _run_main(root)  # should not raise


# =========================================================================
# Tests for main() — Rule 7: README catalog install slug
# =========================================================================

class TestRule7ReadmeSlug:
    """Rule 7: README install command slug must match extension.id."""

    def test_wrong_slug_fails(self, tmp_path):
        bad_readme = textwrap.dedent("""\
            # Test

            ```bash
            specify extension add wrong-slug
            ```

            ```bash
            specify extension add ./superspec --dev
            ```
        """)
        root = _make_project(tmp_path, VALID_MANIFEST, bad_readme)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_obsolete_from_flag_fails(self, tmp_path):
        bad_readme = textwrap.dedent("""\
            # Test

            ```bash
            specify extension add superpowers-bridge --from ./superspec
            ```

            ```bash
            specify extension add ./superspec --dev
            ```

            ```bash
            specify extension add superspec
            ```
        """)
        root = _make_project(tmp_path, VALID_MANIFEST, bad_readme)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_missing_dev_install_fails(self, tmp_path):
        bad_readme = textwrap.dedent("""\
            # Test

            ```bash
            specify extension add superspec
            ```
        """)
        root = _make_project(tmp_path, VALID_MANIFEST, bad_readme)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_missing_catalog_install_fails(self, tmp_path):
        bad_readme = textwrap.dedent("""\
            # Test

            ```bash
            specify extension add ./superspec --dev
            ```
        """)
        root = _make_project(tmp_path, VALID_MANIFEST, bad_readme)
        with pytest.raises(SystemExit):
            _run_main(root)

    def test_correct_slug_passes(self, tmp_path):
        root = _make_project(tmp_path, VALID_MANIFEST, VALID_README)
        _run_main(root)  # should not raise


# =========================================================================
# Full happy-path test
# =========================================================================

class TestHappyPath:
    """Verify main() succeeds on valid input and prints OK message."""

    def test_valid_project_passes(self, tmp_path, capsys):
        root = _make_project(tmp_path, VALID_MANIFEST, VALID_README)
        _run_main(root)
        captured = capsys.readouterr()
        assert "OK" in captured.out
        assert "superspec" in captured.out

    def test_valid_project_with_different_extension_id(self, tmp_path, capsys):
        """A non-superspec extension id should also work if everything is consistent."""
        manifest = textwrap.dedent("""\
            extension:
              id: "myext"
            provides:
              commands:
                - name: "speckit.myext.do-thing"
            hooks:
              after_tasks:
                command: "speckit.myext.tasks"
              before_implement:
                command: "speckit.myext.execute"
              after_implement:
                command: "speckit.myext.review"
        """)
        readme = textwrap.dedent("""\
            # My Ext

            ```bash
            specify extension add myext
            ```

            ```bash
            specify extension add ./superspec --dev
            ```
        """)
        root = _make_project(tmp_path, manifest, readme)
        _run_main(root)
        captured = capsys.readouterr()
        assert "OK" in captured.out
        assert "myext" in captured.out


# =========================================================================
# Tests for the actual repository files (integration-style sanity check)
# =========================================================================

class TestActualRepo:
    """Run validation against the real repository to ensure it stays green."""

    def test_repo_validates_successfully(self, capsys):
        """The real repo must pass its own validation rules."""
        validate_ext.main()
        captured = capsys.readouterr()
        assert "OK" in captured.out
