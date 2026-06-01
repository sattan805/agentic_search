from __future__ import annotations

from pathlib import Path


class RepositoryContext:
    def __init__(self, repository_root: str | Path) -> None:
        self.root = Path(repository_root).resolve()

    def resolve_inside_root(self, path: str) -> Path:
        target = (self.root / path).resolve()
        try:
            target.relative_to(self.root)
        except ValueError as exc:
            raise ValueError(f"repository外のパスは読み込めません: {path}") from exc
        return target

    def to_relative_path(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()
