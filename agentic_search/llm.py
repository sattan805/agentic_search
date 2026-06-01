from __future__ import annotations

from typing import Any


class ChatLLM:
    """Small adapter layer so the agent is not tied to a specific SDK."""

    def __init__(self, provider: str, model: str) -> None:
        self.model = model
        if provider != "openai":
            raise ValueError(f"未対応のLLM providerです: {provider}")

        try:
            from openai import OpenAI
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "openaiパッケージが見つかりません。"
                "`pip install -r requirements.txt` を実行してください。"
            ) from exc

        self.client = OpenAI()

    def complete_with_tools(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> Any:
        return self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
