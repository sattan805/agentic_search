from __future__ import annotations

import json
from typing import Any

from agentic_search.config import CONFIG
from agentic_search.llm import ChatLLM
from agentic_search.tools import build_tool_registry


SYSTEM_PROMPT = """あなたはホスト系システムのCOBOL資産を調査するAgentic Searchエージェントです。

必ずReAct形式で、内部調査では以下を意識してください。
- Thought: 調査方針を立てる
- Action: 必要なツールを呼び出す
- Observation: ツール結果を確認する
- Final: 根拠付きで回答する

調査では次の順序を優先してください。
1. レイアウト定義を探す
2. COPY句を探す
3. COBOLソースを探す
4. 更新処理(REWRITE/WRITE)を確認する
5. 根拠付きで回答する

制約:
- 不明な場合は推測しないでください。
- 根拠として確認したファイルパスと該当する記述を示してください。
- repository配下の情報だけを根拠にしてください。
"""


class CobolSearchAgent:
    def __init__(self) -> None:
        self.llm = ChatLLM(
            provider=CONFIG.llm_provider,
            model=CONFIG.llm_model,
        )
        self.max_steps = CONFIG.max_steps
        self.tools = build_tool_registry(CONFIG.repository_root)

    def run(self, question: str) -> str:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ]

        for _ in range(self.max_steps):
            response = self.llm.complete_with_tools(
                messages=messages,
                tools=self.tools.schemas(),
            )
            message = response.choices[0].message
            messages.append(message.model_dump(exclude_none=True))

            if not message.tool_calls:
                return message.content or ""

            for tool_call in message.tool_calls:
                result = self.tools.execute(
                    tool_call.function.name,
                    json.loads(tool_call.function.arguments or "{}"),
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": tool_call.function.name,
                        "content": json.dumps(result, ensure_ascii=False, indent=2),
                    }
                )

        return "最大調査ステップ数に達しました。質問を絞り込むか、max_stepsを増やしてください。"
