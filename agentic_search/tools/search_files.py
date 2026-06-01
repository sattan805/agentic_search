from __future__ import annotations

import subprocess
from typing import Any

from agentic_search.tools.base import ToolSpec
from agentic_search.tools.repository_context import RepositoryContext


SCHEMA: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "search_files",
        "description": "repository配下のファイル名とファイル内容をキーワード検索します。",
        "parameters": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "検索キーワード。COBOL名、COPY句名、項目名、画面IDなど。",
                }
            },
            "required": ["keyword"],
            "additionalProperties": False,
        },
    },
}


def build(context: RepositoryContext) -> ToolSpec:
    def handler(arguments: dict[str, Any]) -> list[str]:
        keyword = str(arguments["keyword"]).strip()
        if not keyword:
            return []

        matches = set(_search_file_names(context, keyword))
        matches.update(_search_file_contents(context, keyword))
        return sorted(matches)

    return ToolSpec(name="search_files", schema=SCHEMA, handler=handler)


def _search_file_names(context: RepositoryContext, keyword: str) -> list[str]:
    result = subprocess.run(
        ["rg", "--files"],
        cwd=context.root,
        check=True,
        capture_output=True,
        text=True,
    )
    keyword_upper = keyword.upper()
    return [
        line
        for line in result.stdout.splitlines()
        if keyword_upper in line.upper()
    ]


def _search_file_contents(context: RepositoryContext, keyword: str) -> list[str]:
    result = subprocess.run(
        ["rg", "--files-with-matches", "--ignore-case", "--fixed-strings", "--", keyword],
        cwd=context.root,
        check=False,
        capture_output=True,
        text=True,
    )

    if result.returncode == 1:
        return []
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "ripgrep検索に失敗しました")

    return result.stdout.splitlines()
