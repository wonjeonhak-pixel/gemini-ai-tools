import streamlit as st
from utils.gemini import stream_generate


def render_blog_writer():
    st.title("ブログ記事生成")
    st.caption("トピックとキーワードを入力するだけで、構成の整ったブログ記事を生成します。")

    col1, col2 = st.columns([2, 1])

    with col1:
        topic = st.text_input(
            "記事のトピック *",
            placeholder="例：初心者向け Python 入門ガイド",
        )
        keywords = st.text_input(
            "キーワード（カンマ区切り）",
            placeholder="例：Python, プログラミング, 初心者",
        )
        target = st.text_input(
            "ターゲット読者",
            placeholder="例：プログラミング未経験の社会人",
        )

    with col2:
        tone = st.selectbox(
            "文体",
            ["です・ます調（丁寧）", "だ・である調（フォーマル）", "カジュアル", "専門的"],
        )
        length = st.selectbox(
            "文章量",
            ["短め（500字程度）", "標準（1000字程度）", "長め（2000字程度）", "詳細（3000字以上）"],
        )

    if st.button("記事を生成", type="primary", use_container_width=True):
        if not topic:
            st.warning("トピックを入力してください。")
            return

        length_map = {
            "短め（500字程度）": "500字程度",
            "標準（1000字程度）": "1000字程度",
            "長め（2000字程度）": "2000字程度",
            "詳細（3000字以上）": "3000字以上",
        }

        prompt = f"""あなたは SEO と日本語ライティングの専門家です。検索上位を狙える高品質なブログ記事を作成してください。

【基本情報】
- トピック: {topic}
- メインキーワード: {keywords if keywords else "指定なし"}
- 文体: {tone}
- 文章量: {length_map[length]}
- ターゲット読者: {target if target else "一般読者"}

【SEO 要件】
- タイトルにメインキーワードを自然に含める（32字以内が理想）
- 導入文の冒頭100字以内にメインキーワードを入れる
- H2・H3 見出しに関連キーワードや検索されやすいフレーズを盛り込む
- 読者の検索意図（知りたい・やりたい・比べたい）に正面から答える
- 具体的な数字・事例・手順を入れて専門性と信頼性（E-E-A-T）を高める
- 共起語や関連語を本文中に自然に散りばめる

【記事構成】
1. **メタディスクリプション**（120字以内・キーワードを含む検索結果用の説明文）
2. **タイトル**（# ／ キーワード含む・クリックされやすい表現）
3. **導入文**：読者の悩みに共感 → この記事で得られること を明示
4. **目次**：見出し一覧を箇条書きで
5. **本文**：## と ### で階層化。各セクションは結論を先に書き、理由・具体例・補足の順で展開
6. **まとめ**：記事の要点を箇条書きで整理
7. **次のアクション**：読者が次に取るべき行動を1文で提示

マークダウン形式で出力してください。"""

        st.divider()
        st.subheader("生成結果")

        gen = stream_generate(prompt)
        if gen:
            output = st.write_stream(gen)
            if output:
                st.download_button(
                    label="Markdown でダウンロード",
                    data=str(output),
                    file_name="blog_article.md",
                    mime="text/markdown",
                )
