# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py

# Run with a specific port
streamlit run app.py --server.port 8502
```

## Environment

- **Python 3.10 以上が必須** — `X | Y` 型ヒント構文（`GenerativeModel | None` など）を使用しているため。
- **仮想環境の推奨セットアップ:**
  ```bash
  python -m venv venv
  venv\Scripts\activate   # Windows
  pip install -r requirements.txt
  ```

## Gemini API キーの取得と設定

- キーの取得先: [Google AI Studio](https://aistudio.google.com/) → 「Get API key」
- 設定方法は2通り:
  1. **UI から入力**（推奨）— アプリ起動後、サイドバーのテキストボックスに入力。`st.session_state["gemini_api_key"]` に保存されるが、**ブラウザセッションをまたいで永続化されない**（再起動のたびに再入力が必要）。
  2. **`.env` ファイル** — `.env.example` をコピーして `.env` を作り `GEMINI_API_KEY=AIza...` を記載。`utils/gemini.py` が起動時に自動読み込みする。

## Architecture

### Request flow

```
app.py (sidebar + routing)
  └── tools/<tool>.py  (UI + prompt construction)
        └── utils/gemini.stream_generate(prompt)
              └── Gemini API (gemini-2.5-flash, streaming)
```

`app.py` owns the sidebar (API key input, tool selector) and dispatches to a single `render_*()` function per tool. There is no shared state between tools beyond the API key in `st.session_state`.

### Adding a new tool

1. `tools/my_tool.py` を作り `render_my_tool()` を実装する（後述のUIパターンに従う）。
2. `app.py` の `TOOLS` dict に `"アイコン  表示名": render_my_tool` を追加する — ルーティングは自動。

### UI パターン（全ツール共通）

各 `render_*()` は以下の構造に従う:

```python
def render_my_tool():
    st.title("ツール名")
    st.caption("説明文")

    # --- 入力フォーム ---
    # st.columns([2, 1]) で左に主要入力、右にオプション設定を置く

    if st.button("生成ボタン", type="primary", use_container_width=True):
        # バリデーション（必須項目チェック）
        if not required_field:
            st.warning("...")
            return

        prompt = f"""..."""   # インライン f-string でプロンプト構築

        st.divider()
        st.subheader("生成結果")

        gen = stream_generate(prompt)
        if gen:
            output = st.write_stream(gen)   # ストリーミング表示、戻り値が完成テキスト
            if output:
                st.download_button(...)     # ダウンロードボタンは生成後に表示
```

### Key conventions

- **全生成は `stream_generate(prompt)`（`utils/gemini.py`）を経由する。** 戻り値は generator または `None`（APIキー未設定 / エラー時）。必ず `if gen:` でガードしてから `st.write_stream(gen)` を呼ぶ。
- **`st.write_stream(gen)` の戻り値が完成テキスト文字列** — チャンクを手動で蓄積せずこれをダウンロードボタンに渡す。
- **Streamlit はユーザー操作のたびにスクリプト全体を再実行する。** ツール間の共有状態は `st.session_state` に限定し、モジュールレベルの変数に実行結果を保持しない。
- **プロンプトは日本語で記述し、日本語での出力を指示する。** 例外はメール返信ツール（英語出力の選択肢あり）のみ。
- モデル名（`gemini-2.5-flash`）は `utils/gemini.py` の `MODEL_NAME` 定数1箇所で管理 — グローバルに変更したい場合はここを修正。
- SNS ツールのプラットフォーム別設定（文字数制限・ポイント）は `tools/sns_writer.py` の `PLATFORM_SETTINGS` dict で管理。プラットフォームを追加する場合はこの dict にエントリを追加する。
- 認証・DB・永続ストレージなし。完全にステートレスな個人用ツール。
