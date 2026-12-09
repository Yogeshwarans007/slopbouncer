from slopbouncer.diff import (
    is_doc_file,
    is_source_file,
    is_test_file,
    language_for,
    parse_patch,
    split_diff,
)


def test_parse_patch():
    patch = "@@ -1,3 +1,3 @@\n context\n-old line\n+new line\n+another"
    added, removed = parse_patch(patch)
    assert added == ["new line", "another"]
    assert removed == ["old line"]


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
    assert files[1].status == "added"
    assert 'print("hello")' in files[0].patch


def test_split_diff_ignores_preamble():
    assert split_diff("commit abc\nAuthor: me\n\n" + SAMPLE)[0].path == "src/app.py"
    assert split_diff("") == []
