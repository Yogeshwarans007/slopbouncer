import pytest

from slopbouncer.config import Config, load_config


def test_defaults_when_missing(tmp_path):
    assert load_config(tmp_path / "nope.toml") == Config()


def test_skip_label_default():
    assert Config().skip_label == "slopbouncer:skip"


def test_load_skip_label(tmp_path):
    p = tmp_path / "slopbouncer.toml"
    p.write_text('skip_label = "triage:skip"\n')
    assert load_config(p).skip_label == "triage:skip"


def test_load(tmp_path):
    p = tmp_path / "slopbouncer.toml"
    p.write_text('threshold = 40\nlabel = "triage"\ncomment = false\n')
    cfg = load_config(p)
    assert cfg.threshold == 40
    assert cfg.label == "triage"
    assert cfg.comment is False
    assert cfg.max_files == Config().max_files


def test_unknown_keys_raise_with_suggestions(tmp_path):
    p = tmp_path / "slopbouncer.toml"
    p.write_text("treshold = 40\nbanana = 1\nthreshold = 50\n")
    with pytest.raises(ValueError) as excinfo:
        load_config(p)
    msg = str(excinfo.value)
    assert str(p) in msg
    assert "unknown setting(s)" in msg
    assert "'treshold' (did you mean 'threshold'?)" in msg
    assert "'banana'" in msg


def test_typo_alone_raises(tmp_path):
    p = tmp_path / ".github" / "slopbouncer.toml"
    p.parent.mkdir()
    p.write_text("treshold = 40\n")
    with pytest.raises(ValueError, match=r"did you mean 'threshold'"):
        load_config(p)
