from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SEARCH_ROOT = PROJECT_ROOT / "repository"


@dataclass(frozen=True)
class AppConfig:
    repository_root: Path
    llm_provider: str = "openai"
    llm_model: str = "gpt-4.1-mini"
    max_steps: int = 8


CONFIG = AppConfig(
    repository_root=SEARCH_ROOT,
)
