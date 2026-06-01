from __future__ import annotations

import argparse

from agentic_search.agent import CobolSearchAgent


def main() -> None:
    parser = argparse.ArgumentParser(
        description="COBOL資産向け Agentic Search サンプル"
    )
    parser.add_argument("question", help="自然言語の調査質問")
    args = parser.parse_args()

    agent = CobolSearchAgent()
    print(agent.run(args.question))


if __name__ == "__main__":
    main()
