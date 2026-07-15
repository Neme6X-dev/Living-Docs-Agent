"""Tests pour le module trigger — classify_change avec dépôt Git temporaire."""

import subprocess
import tempfile
from pathlib import Path

import pytest

from docagent.trigger import classify_change
from docagent.trigger.diff_parser import get_changed_lines, get_file_at_ref
from docagent.trigger.ast_extractor import extract_symbols

_FIXTURES = Path(__file__).parent / "fixtures"


def _git(repo: str, *args: str) -> None:
    subprocess.run(
        ["git"] + list(args),
        cwd=repo,
        capture_output=True,
        check=True,
    )


@pytest.fixture
def temp_repo_two_commits() -> str:
    """Crée un dépôt Git temporaire avec before puis after en deux commits."""
    with tempfile.TemporaryDirectory() as tmpdir:
        _git(tmpdir, "init", "--initial-branch=main")
        _git(tmpdir, "config", "user.email", "test@test.com")
        _git(tmpdir, "config", "user.name", "Test")

        before = _FIXTURES / "before" / "utils.c"
        dst = Path(tmpdir) / "utils.c"
        dst.write_bytes(before.read_bytes())

        _git(tmpdir, "add", "utils.c")
        _git(tmpdir, "commit", "-m", "initial")

        after = _FIXTURES / "after" / "utils.c"
        dst.write_bytes(after.read_bytes())

        _git(tmpdir, "add", "utils.c")
        _git(tmpdir, "commit", "-m", "update")

        yield tmpdir


class TestClassifyChange:
    """Scénarios déjà validés manuellement."""

    def test_public_function_signature_changed_triggers(
        self, temp_repo_two_commits: str,
    ) -> None:
        """add a un paramètre supplémentaire → signature touchée → notifier."""
        results = classify_change(
            temp_repo_two_commits,
            "HEAD~1",
            "HEAD",
            "utils.c",
        )
        add = next(r for r in results if r["name"] == "add")
        assert add["signature_touched"] is True
        assert add["should_notify_doc_agent"] is True

    def test_static_function_body_changed_does_not_trigger(
        self, temp_repo_two_commits: str,
    ) -> None:
        """internal_helper a le corps modifié mais pas la signature → pas de notif."""
        results = classify_change(
            temp_repo_two_commits,
            "HEAD~1",
            "HEAD",
            "utils.c",
        )
        helper = next(r for r in results if r["name"] == "internal_helper")
        assert helper["signature_touched"] is False
        assert helper["body_touched"] is True
        assert helper["should_notify_doc_agent"] is False


class TestDiffParser:
    """Tests unitaires pour diff_parser."""

    def test_get_changed_lines_finds_signature(
        self, temp_repo_two_commits: str,
    ) -> None:
        """Vérifie que la ligne de signature de add est dans changed_lines."""
        changed = get_changed_lines(
            temp_repo_two_commits, "HEAD~1", "HEAD", "utils.c",
        )
        # add signature est à la ligne 11 (1-based) dans after
        assert 11 in changed

    def test_get_changed_lines_finds_body(
        self, temp_repo_two_commits: str,
    ) -> None:
        """Vérifie que les lignes du corps de internal_helper sont modifiées."""
        changed = get_changed_lines(
            temp_repo_two_commits, "HEAD~1", "HEAD", "utils.c",
        )
        # internal_helper body: lignes 4-9 (1-based) in after
        assert any(l in changed for l in (4, 5, 6, 7, 8, 9))


class TestAstExtractor:
    """Tests unitaires pour ast_extractor (sans Git)."""

    def test_c_functions_before(self) -> None:
        """Vérifie les symboles extraits de before/utils.c."""
        content = (_FIXTURES / "before" / "utils.c").read_bytes()
        symbols = extract_symbols(content, "utils.c")
        assert len(symbols) == 2

        names = {s["name"] for s in symbols}
        assert names == {"add", "internal_helper"}

    def test_c_functions_after(self) -> None:
        """Vérifie les symboles extraits de after/utils.c."""
        content = (_FIXTURES / "after" / "utils.c").read_bytes()
        symbols = extract_symbols(content, "utils.c")
        assert len(symbols) == 2

    def test_static_not_public(self) -> None:
        content = (_FIXTURES / "before" / "utils.c").read_bytes()
        symbols = extract_symbols(content, "utils.c")
        helper = next(s for s in symbols if s["name"] == "internal_helper")
        assert helper["is_public"] is False

    def test_public_is_public(self) -> None:
        content = (_FIXTURES / "before" / "utils.c").read_bytes()
        symbols = extract_symbols(content, "utils.c")
        add = next(s for s in symbols if s["name"] == "add")
        assert add["is_public"] is True

    def test_body_lines_not_none(self) -> None:
        content = (_FIXTURES / "before" / "utils.c").read_bytes()
        symbols = extract_symbols(content, "utils.c")
        for s in symbols:
            assert s["body_lines"] is not None
