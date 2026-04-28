# `app.py` 解説 — Streamlit アプリの「骨格」を読み解く

---

## このファイルの役割

`app.py` はアプリ全体の **エントランス（入口）** です。
ユーザーがブラウザで開いたとき、最初に実行されるファイルです。

役割は大きく2つだけです。

1. **サイドバーを描画する**（APIキー入力・ツール選択）
2. **選ばれたツールに処理を渡す**

ツールそのものの中身（ブログ生成のUI・プロンプトなど）は `tools/` フォルダの各ファイルに任せています。

---

## コードを順番に読む

### ① ページ設定

```python
st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)
```

Streamlit でページ全体の設定をします。**必ずスクリプトの先頭で呼ぶ必要があります。**

| 引数 | 意味 |
|---|---|
| `page_title` | ブラウザのタブに表示されるタイトル |
| `page_icon` | タブのファビコン |
| `layout="wide"` | 画面幅を広く使う（デフォルトは中央寄せの狭いレイアウト） |
| `initial_sidebar_state="expanded"` | 起動時にサイドバーを開いた状態にする |

---

### ② サイドバー

```python
with st.sidebar:
    ...
```

`with st.sidebar:` ブロックの中に書いたものはすべて **左のサイドバーに表示** されます。
ブロックの外に書いたものはメインエリアに表示されます。

---

### ③ APIキー入力

```python
api_key = st.text_input(
    "Gemini API キー",
    type="password",
    key="gemini_api_key",
)
```

`type="password"` で入力文字が `●●●` で隠れます。

重要なのは **`key="gemini_api_key"`** です。
これを指定すると、入力された値が自動的に `st.session_state["gemini_api_key"]` に保存されます。
`utils/gemini.py` はこのキーを読み取って Gemini API に接続します。

```python
if api_key:
    st.success("APIキー設定済み", icon="✅")
else:
    st.warning("APIキーを入力してください", icon="🔑")
```

入力の有無に応じてサイドバーにメッセージを出し分けます。

---

### ④ ツール一覧（辞書でルーティングを管理）

```python
TOOLS = {
    "📝  ブログ記事生成": render_blog_writer,
    "📧  メール返信作成": render_email_reply,
    "📋  文章要約":       render_summarizer,
    ...
}
```

ここが `app.py` で一番重要な設計ポイントです。
**辞書のキーが「表示名」、値が「実行する関数」** になっています。

新しいツールを追加したいとき、この辞書に1行足すだけで自動的にサイドバーに表示され、動くようになります。

---

### ⑤ ラジオボタンで選択

```python
selected = st.radio(
    label="ツール選択",
    options=list(TOOLS.keys()),
    label_visibility="collapsed",
)
```

`TOOLS.keys()`（辞書のキー一覧）をそのままラジオボタンの選択肢として渡しています。
`label_visibility="collapsed"` は「ツール選択」というラベル文字を非表示にするオプションです。

---

### ⑥ ルーティング（仕上げ）

```python
TOOLS[selected]()
```

たった **1行** です。
`selected` には選ばれたキー（例: `"📝  ブログ記事生成"`）が入っているので、
`TOOLS[selected]` で対応する関数（`render_blog_writer`）を取り出し、`()` で呼び出しています。

if文の羅列を使わずに辞書でルーティングしているのがポイントです。

---

## 全体の流れ（まとめ）

```
streamlit run app.py
        ↓
ページ設定（set_page_config）
        ↓
サイドバー描画
  ├─ APIキー入力 → st.session_state に保存
  └─ ラジオボタンでツール選択
        ↓
TOOLS[selected]()  ← 選ばれたツールの render 関数を1行で呼ぶ
        ↓
tools/*.py がメインエリアを描画
```

**Streamlit はユーザーが何か操作するたびにこのスクリプト全体を上から再実行します。**
ラジオボタンを切り替えるたびに `TOOLS[selected]()` が再評価され、別のツールが表示される仕組みです。

---

## ポイントまとめ

| 設計 | なぜそうしているか |
|---|---|
| `TOOLS` 辞書でルーティング | ツール追加時の変更箇所を1箇所に集約するため |
| `key="gemini_api_key"` | `session_state` 経由で全ツールからAPIキーを参照できるようにするため |
| `with st.sidebar:` でまとめる | サイドバーとメインエリアのコードを明確に分離するため |
| 各ツールの処理を `tools/` に委譲 | `app.py` をシンプルに保ち、ツールごとに独立して修正できるようにするため |
