from __future__ import annotations

from pathlib import Path
from typing import Any

from agentic_search.tools import read_file, search_files
from agentic_search.tools.base import ToolSpec
from agentic_search.tools.repository_context import RepositoryContext


class ToolRegistry:
    def __init__(self, specs: list[ToolSpec]) -> None:
        self._specs = {spec.name: spec for spec in specs}

    def schemas(self) -> list[dict[str, Any]]:
        return [spec.schema for spec in self._specs.values()]

    def execute(self, name: str, arguments: dict[str, Any]) -> Any:
        spec = self._specs.get(name)
        if spec is None:
            return {"error": f"未定義のツールです: {name}"}

        try:
            return spec.handler(arguments)
        except Exception as exc:  # noqa: BLE001 - tool errors should be visible to the LLM
            return {"error": str(exc)}


def build_tool_registry(repository_root: str | Path) -> ToolRegistry:
    context = RepositoryContext(repository_root)
    return ToolRegistry(
        specs=[
            search_files.build(context),
            read_file.build(context),
        ]
    )
