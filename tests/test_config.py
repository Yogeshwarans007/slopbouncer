from slopbouncer.config import Config, load_config


def test_defaults_when_missing(tmp_path):
    assert load_config(tmp_path / "nope.toml") == Config()


def test_load(tmp_path):
    p = tmp_path / "slopbouncer.toml"
    p.write_text('threshold = 40\nlabel = "triage"\ncomment = false\n')
    cfg = load_config(p)
    assert cfg.threshold == 40
    assert cfg.label == "triage"
    assert cfg.comment is False
    assert cfg.max_files == Config().max_files
