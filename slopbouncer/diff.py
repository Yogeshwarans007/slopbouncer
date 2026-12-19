import re

from .models import ChangedFile

DOC_EXTENSIONS = {".md", ".rst", ".txt", ".adoc"}

LANGUAGES = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".go": "go",
    ".rb": "ruby",
    ".java": "java",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".rs": "rust",
    ".php": "php",
}


def extension(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    if "." not in name:
        return ""
    return "." + name.rsplit(".", 1)[1].lower()


def language_for(path: str) -> str | None:
    return LANGUAGES.get(extension(path))


def is_doc_file(path: str) -> bool:
    return extension(path) in DOC_EXTENSIONS or path.startswith("docs/")


def is_test_file(path: str) -> bool:
    *directories, name = path.split("/")
    if any(part in {"test", "tests", "__tests__", "spec"} for part in directories):
        return True
    if name.startswith("test_"):
        return True

    suffix = extension(path)
    stem = name.rsplit(".", 1)[0]

    if suffix in {".py", ".go"}:
        return stem.endswith("_test")
    if suffix in {".js", ".jsx", ".mjs", ".ts", ".tsx"}:
        return stem.endswith((".test", ".spec"))
    if suffix == ".rb":
        return stem.endswith("_spec")
    if suffix in {".java", ".cs"}:
        return stem.endswith(("Test", "Tests"))
    return False


def is_source_file(path: str) -> bool:
    return language_for(path) is not None and not is_test_file(path)


def parse_patch(patch: str | None) -> tuple[list[str], list[str]]:
    """Split a unified diff into (added, removed) lines, without the +/- prefix."""
    if not patch:
        return [], []
    added, removed = [], []
    in_hunk = False
    for line in patch.splitlines():
        if line.startswith("@@"):
            in_hunk = True
            continue
        if line.startswith("\\ No newline at end of file"):
            continue
        if not in_hunk and line.startswith(("+++ ", "--- ")):
            continue
        if line.startswith("+"):
            added.append(line[1:])
        elif line.startswith("-"):
            removed.append(line[1:])
    return added, removed


class _DiffSplitter:
    def __init__(self):
        self.files: list[ChangedFile] = []
        self.current: ChangedFile | None = None
        self.lines: list[str] = []

    def finish(self):
        if self.current is None:
            return
        patch = "\n".join(self.lines)
        added, removed = parse_patch(patch)
        self.current.patch = patch
        self.current.additions = len(added)
        self.current.deletions = len(removed)
        self.files.append(self.current)

    def feed(self, line: str):
        if line.startswith("diff --git "):
            self.finish()
            self.current = ChangedFile(path="")
            self.lines = []
            return
        if self.current is None:
            return  # anything before the first file header (e.g. a commit message)
        if line.startswith("+++ "):
            self.current.path = line[4:].removeprefix("b/")
        elif line.startswith("new file mode"):
            self.current.status = "added"
        elif line.startswith("deleted file mode"):
            self.current.status = "removed"
        self.lines.append(line)


def split_diff(text: str) -> list[ChangedFile]:
    """Turn the output of ``git diff`` into ChangedFile objects."""
    splitter = _DiffSplitter()
    for line in text.splitlines():
        splitter.feed(line)
    splitter.finish()
    return splitter.files


_WORD_RE = re.compile(r"[a-z0-9]+")


def words(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())
