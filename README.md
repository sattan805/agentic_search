# COBOL資産向け Agentic Search サンプル

PythonとOpenAI APIのFunction Callingだけで構成した、最小構成のAgentic Searchアプリです。
LangChain、LangGraph、ベクトルDBは使っていません。

## ディレクトリ構成

```text
.
├─ agentic_search/
│  ├─ agent.py        # ReAct方針のLLMループ
│  ├─ cli.py          # CLIエントリポイント
│  ├─ config.py       # repository / LLM / max_steps設定
│  ├─ llm.py          # LLM provider / model切り替え
│  └─ tools/
│     ├─ registry.py  # ツール登録
│     ├─ search_files.py
│     └─ read_file.py
├─ repository/
│  ├─ cobol/
│  ├─ copy/
│  ├─ layout/
│  ├─ screen/
│  └─ jcl/
├─ requirements.txt
└─ prompt.txt
```

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
```

## 実行方法

```bash
python -m agentic_search.cli "顧客名を更新しているプログラムは？"
```

モデルを変更する場合:

```python
# agentic_search/config.py
SEARCH_ROOT = PROJECT_ROOT / "repository"

CONFIG = AppConfig(
    repository_root=SEARCH_ROOT,
    llm_provider="openai",
    llm_model="gpt-4.1-mini",
    max_steps=8,
)
```

検索対象を別フォルダにする場合は `SEARCH_ROOT` を変更します。

```python
# agentic_search/config.py
SEARCH_ROOT = Path("/path/to/your/cobol-assets")
```

LLM providerを切り替える場合は `agentic_search/llm.py` にprovider実装を追加し、`agentic_search/config.py` の `CONFIG` を変更します。

```bash
python -m agentic_search.cli "顧客名を更新しているプログラムは？"
```

## サンプル質問

```bash
python -m agentic_search.cli "顧客名を更新しているプログラムは？"
python -m agentic_search.cli "顧客マスタを参照しているバッチは？"
python -m agentic_search.cli "CUST001画面に関連するCOBOLは？"
python -m agentic_search.cli "CUSTREC COPY句を使用しているプログラムは？"
```

出力例:

```text
顧客名を更新しているプログラムは CUSTUPD です。

根拠:
- layout/CUSTOMER-MASTER.layout で CUST-NAME が顧客名として定義されています。
- copy/CUSTREC.cpy に CUST-NAME が含まれています。
- cobol/CUSTUPD.cbl は COPY CUSTREC を使用し、MOVE WS-INPUT-NAME TO CUST-NAME の後に REWRITE CUST-REC を実行しています。
```

## 期待される調査の流れ

エージェントはシステムプロンプトに従い、概ね次の順序で探索します。

1. レイアウト定義を探す
2. COPY句を探す
3. COBOLソースを探す
4. 更新処理(REWRITE/WRITE)を確認する
5. ファイルパスと根拠を示して回答する

## 実装済みツール

### search_files

`repository` 配下を再帰的に検索します。

- ファイル名検索
- ファイル内容検索
- 大文字小文字を区別しない検索
- 内部実装は `ripgrep` (`rg`) を使用

### read_file

`repository` 配下のテキストファイルを読み込みます。
repository外のパスは読み込まないように制限しています。

## 拡張方針

将来的な拡張は `agentic_search/tools/` 配下にツールごとの `.py` ファイルを追加し、`registry.py` に登録する形を想定しています。

- ベクトル検索: `semantic_search` ツールを追加
- Embedding: インデックス作成コマンドを追加
- COPY句依存関係解析: `analyze_copy_dependencies` ツールを追加
- CALL関係解析: `analyze_call_graph` ツールを追加
- JCL依存関係解析: `analyze_jcl_dependencies` ツールを追加
