import streamlit as st
from utils.gemini import stream_generate


def render_title_generator():
    st.title("タイトル・見出し生成")
    st.caption("内容を入力すると、クリックされやすいタイトルや見出しを複数提案します。")

    col1, col2 = st.columns([2, 1])

    with col1:
        content = st.text_area(
            "記事・コンテンツの内容または概要 *",
            height=150,
            placeholder="例：Python の基本的なデータ型（整数、文字列、リスト、辞書）の使い方を初心者向けに解説した記事",
        )

    with col2:
        usage = st.selectbox(
            "用途",
            [
                "ブログ記事タイトル",
                "メールの件名",
                "SNS 投稿タイトル",
                "YouTube 動画タイトル",
                "プレゼン・資料タイトル",
                "セクション見出し（H2/H3）",
            ],
        )
        style = st.selectbox(
            "スタイル",
            [
                "ミックス（いろいろなスタイルで）",
                "疑問形（読者の興味を引く）",
                "数字入り（具体的・信頼感）",
                "ハウツー形式（方法・やり方）",
                "ベネフィット訴求（メリット強調）",
                "緊急性・希少性",
            ],
        )

    count = st.slider("生成する候補数", min_value=3, max_value=10, value=5)

    if st.button("タイトルを生成", type="primary", use_container_width=True):
        if not content:
            st.warning("内容・概要を入力してください。")
            return

        style_instructions = {
            "ミックス（いろいろなスタイルで）": "疑問形・数字入り・ハウツー形式・ベネフィット訴求など、異なるスタイルを混ぜて",
            "疑問形（読者の興味を引く）": "読者の疑問や悩みを刺激する疑問形で",
            "数字入り（具体的・信頼感）": "数字を含めて具体的かつ信頼感のある表現で",
            "ハウツー形式（方法・やり方）": "「〜する方法」「〜のやり方」など具体的な手順を示す表現で",
            "ベネフィット訴求（メリット強調）": "読者が得られるメリット・効果を前面に出す表現で",
            "緊急性・希少性": "「今すぐ」「〜だけ」など緊急性や希少性を感じさせる表現で",
        }

        prompt = f"""あなたはコピーライターの専門家です。以下の内容に対して、{usage} として使える魅力的なタイトル候補を {count} 個作成してください。

【内容・概要】
{content}

【スタイル】
{style_instructions[style]}作成してください。

【出力形式】
番号付きリストで出力してください。各タイトルの後ろに（）でそのタイトルの特徴や狙いを一言添えてください。
日本語で作成してください。"""

        st.divider()
        st.subheader("タイトル候補")

        gen = stream_generate(prompt)
        if gen:
            output = st.write_stream(gen)
            if output:
                st.download_button(
                    label="テキストをダウンロード",
                    data=str(output),
                    file_name="titles.txt",
                    mime="text/plain",
                )
