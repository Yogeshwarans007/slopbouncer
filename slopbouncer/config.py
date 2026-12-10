import tomllib
from dataclasses import dataclass, fields
from pathlib import Path

DEFAULT_PATH = ".github/slopbouncer.toml"


@dataclass
class Config:
    # anything scoring below this gets the label
    threshold: int = 60
    label: str = "needs-human-review"
    comment: bool = True
    # maintainers can add this label to a PR or issue to opt it out
    skip_label: str = "slopbouncer:skip"

    min_description_length: int = 30
    boilerplate_min_hits: int = 3

    max_files: int = 30
    max_changed_lines: int = 800

    duplicate_threshold: float = 0.6


def load_config(path: str | Path | None = None) -> Config:
    path = Path(path or DEFAULT_PATH)
    if not path.is_file():
        return Config()
    with path.open("rb") as f:
        data = tomllib.load(f)
    known = {f.name for f in fields(Config)}
    return Config(**{k: v for k, v in data.items() if k in known})
