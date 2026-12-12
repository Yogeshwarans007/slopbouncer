import difflib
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


def _format_unknown_keys(unknown: list[str], known: set[str]) -> str:
    parts: list[str] = []
    for key in unknown:
        suggestions = difflib.get_close_matches(key, known, n=1, cutoff=0.6)
        if suggestions:
            parts.append(f"'{key}' (did you mean '{suggestions[0]}'?)")
        else:
            parts.append(f"'{key}'")
    return ", ".join(parts)


def load_config(path: str | Path | None = None) -> Config:
    path = Path(path or DEFAULT_PATH)
    if not path.is_file():
        return Config()
    with path.open("rb") as f:
        data = tomllib.load(f)
    known = {f.name for f in fields(Config)}
    unknown = sorted(k for k in data if k not in known)
    if unknown:
        raise ValueError(f"{path}: unknown setting(s): {_format_unknown_keys(unknown, known)}")
    return Config(**{k: v for k, v in data.items() if k in known})
