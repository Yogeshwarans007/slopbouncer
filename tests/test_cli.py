import json

from slopbouncer.cli import main

DIFF = """\
diff --git a/src/app.py b/src/app.py
--- a/src/app.py
+++ b/src/app.py
@@ -1 +1 @@
-x = 1
+x = 2
"""


def test_check_command(tmp_path, capsys):
    (tmp_path / "d.diff").write_text(DIFF)
    (tmp_path / "body.md").write_text(
        "Fixes #1\n\nChanges x from one to two because two is correct here."
    )
    code = main(
        [
            "check",
            "--diff",
            str(tmp_path / "d.diff"),
            "--body",
            str(tmp_path / "body.md"),
            "--config",
            str(tmp_path / "none.toml"),
        ]
    )
    assert code == 0
    out = capsys.readouterr().out
    assert out.startswith("score:")
    assert "no-tests" in out


def test_action_needs_env(monkeypatch, capsys):
    for var in ["GITHUB_EVENT_NAME", "GITHUB_EVENT_PATH", "GITHUB_REPOSITORY", "GITHUB_TOKEN"]:
        monkeypatch.delenv(var, raising=False)
    assert main(["action"]) == 2
    assert "missing environment variable" in capsys.readouterr().err


def test_action_runs(monkeypatch, tmp_path):
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"action": "closed", "pull_request": {"number": 1}}))
    monkeypatch.setenv("GITHUB_EVENT_NAME", "pull_request")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setenv("GITHUB_TOKEN", "t")
    assert main(["action", "--config", str(tmp_path / "x.toml")]) == 0
