import streamlit as st
from utils.gemini import stream_generate


def render_summarizer():
    st.title("文章要約")
    st.caption("長い文章を入力すると、指定した形式・長さで要約します。")

    text = st.text_area(
        "要約したい文章 *",
        height=220,
        placeholder="ここに要約したい文章を貼り付けてください...",
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        style = st.selectbox(
            "要約スタイル",
            ["箇条書き（ポイント整理）", "段落形式（読みやすい文章）", "1文で簡潔に"],
        )

    with col2:
        length = st.selectbox(
            "要約の長さ",
            ["超短め（50字以内）", "短め（100字程度）", "標準（200字程度）", "詳しめ（400字程度）"],
        )

    with col3:
        focus = st.selectbox(
            "重点を置く観点",
            ["全体をバランスよく", "重要なポイントのみ", "結論・アクションアイテム", "数字・データのみ"],
        )

    if st.button("要約する", type="primary", use_container_width=True):
        if not text:
            st.warning("要約したい文章を入力してください。")
            return

        length_map = {
            "超短め（50字以内）": "50字以内",
            "短め（100字程度）": "100字程度",
            "標準（200字程度）": "200字程度",
            "詳しめ（400字程度）": "400字程度",
        }

        style_instructions = {
            "箇条書き（ポイント整理）": "箇条書き（・）で重要ポイントを整理して",
            "段落形式（読みやすい文章）": "読みやすい段落形式の文章で",
            "1文で簡潔に": "1文のみで",
        }

        prompt = f"""以下の文章を日本語で要約してください。

【要約スタイル】{style_instructions[style]}要約してください。
【要約の長さ】{length_map[length]}
【重点を置く観点】{focus}

【対象文章】
{text}

要約のみを出力し、「要約:」などの前置きは不要です。"""

        st.divider()
        st.subheader("要約結果")

        gen = stream_generate(prompt)
        if gen:
            output = st.write_stream(gen)
            if output:
                char_count = len(str(output))
                st.caption(f"文字数: {char_count}字")
                st.download_button(
                    label="テキストをダウンロード",
                    data=str(output),
                    file_name="summary.txt",
                    mime="text/plain",
                )
