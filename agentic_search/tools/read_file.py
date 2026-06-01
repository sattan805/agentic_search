from __future__ import annotations

from typing import Any

from agentic_search.tools.base import ToolSpec
from agentic_search.tools.repository_context import RepositoryContext


SCHEMA: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "repository配下のテキストファイルを読み込みます。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "repositoryルートからの相対パス。",
                }
            },
            "required": ["path"],
            "additionalProperties": False,
        },
    },
}


def build(context: RepositoryContext) -> ToolSpec:
    def handler(arguments: dict[str, Any]) -> str:
        path = str(arguments["path"])
        target = context.resolve_inside_root(path)
        if not target.is_file():
            raise FileNotFoundError(f"ファイルが見つかりません: {path}")
        return target.read_text(encoding="utf-8", errors="ignore")

    return ToolSpec(name="read_file", schema=SCHEMA, handler=handler)
