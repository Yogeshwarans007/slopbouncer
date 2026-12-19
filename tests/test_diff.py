import pytest

from slopbouncer.diff import (
    is_doc_file,
    is_source_file,
    is_test_file,
    language_for,
    parse_patch,
    split_diff,
)
from slopbouncer.models import ChangedFile


def test_parse_patch():
    patch = "@@ -1,3 +1,3 @@\n context\n-old line\n+new line\n+another"
    added, removed = parse_patch(patch)
    assert added == ["new line", "another"]
    assert removed == ["old line"]


def test_parse_patch_empty_or_none():
    assert parse_patch(None) == ([], [])
    assert parse_patch("") == ([], [])


def test_changed_file_lines_properties():
    no_patch = ChangedFile(path="image.png", status="added", patch=None)
    assert no_patch.added_lines == []
    assert no_patch.removed_lines == []

    renamed = ChangedFile(path="new.py", status="renamed", previous_path="old.py", patch=None)
    assert renamed.added_lines == []
    assert renamed.removed_lines == []

    with_patch = ChangedFile(
        path="src/app.py",
        patch="@@ -1,2 +1,2 @@\n context\n-old\n+new\n\\ No newline at end of file",
    )
    assert with_patch.added_lines == ["new"]
    assert with_patch.removed_lines == ["old"]


def test_file_kinds():
    assert is_test_file("tests/test_api.py")
    assert is_test_file("pkg/test_utils.py")
    assert not is_test_file("src/api.py")
    assert is_doc_file("README.md")
    assert is_doc_file("docs/guide.html")
    assert language_for("src/App.TSX") == "typescript"
    assert language_for("Makefile.bak") is None
    assert is_source_file("src/api.py")
    assert not is_source_file("tests/test_api.py")


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("tests/test_api.py", True),
        ("test/unit/api.py", True),
        ("pkg/tests/helpers.py", True),
        ("src/utils/test_parse.py", True),
        ("src/utils/parse_test.py", True),
        ("server/handler_test.go", True),
        ("src/components/Button.test.tsx", True),
        ("src/api.spec.ts", True),
        ("lib/__tests__/format.js", True),
        ("spec/models/user_spec.rb", True),
        ("tests/conftest.py", True),
        ("src/test/java/com/acme/UserServiceTest.java", True),
        ("Acme.Tests/ParserTests.cs", True),
        ("src/api.py", False),
        ("src/testing_utils.py", False),
        ("src/latest.py", False),
        ("src/contest.go", False),
        ("attestation.ts", False),
        ("src/Test.md", False),
    ],
)
def test_is_test_file_conventions(path: str, expected: bool) -> None:
    assert is_test_file(path) is expected


SAMPLE = """\
diff --git a/src/app.py b/src/app.py
index 83db48f..bf269f4 100644
--- a/src/app.py
+++ b/src/app.py
@@ -1,2 +1,2 @@
 import os
-print("hi")
+print("hello")
diff --git a/notes.txt b/notes.txt
new file mode 100644
index 0000000..e69de29
--- /dev/null
+++ b/notes.txt
@@ -0,0 +1 @@
+todo
"""


def test_split_diff_paths_and_status():
    files = split_diff(SAMPLE)
    assert [f.path for f in files] == ["src/app.py", "notes.txt"]
    assert files[0].additions == 1
    assert files[0].deletions == 1
    assert files[0].added_lines == ['print("hello")']
    assert files[0].removed_lines == ['print("hi")']
    assert files[1].status == "added"
    assert files[1].additions == 1
    assert files[1].deletions == 0
    assert 'print("hello")' in files[0].patch


def test_split_diff_ignores_preamble():
    assert split_diff("commit abc\nAuthor: me\n\n" + SAMPLE)[0].path == "src/app.py"
    assert split_diff("") == []
