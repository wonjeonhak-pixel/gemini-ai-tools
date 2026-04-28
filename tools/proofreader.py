import streamlit as st
from utils.gemini import stream_generate


def render_proofreader():
    st.title("文章校正・改善")
    st.caption("文章を貼り付けると、指定した観点で校正・改善した文章を出力します。")

    text = st.text_area(
        "校正・改善したい文章 *",
        height=220,
        placeholder="ここに改善したい文章を入力してください...",
    )

    col1, col2 = st.columns(2)

    with col1:
        mode = st.selectbox(
            "改善モード",
            [
                "総合校正（誤字・文法・読みやすさ）",
                "読みやすさの向上（構成・流れ）",
                "簡潔にする（冗長な表現を削除）",
                "フォーマル化（ビジネス向けに整える）",
                "カジュアル化（親しみやすくする）",
                "説得力を高める（論理・根拠を強化）",
            ],
        )

    with col2:
        show_diff = st.selectbox(
            "出力形式",
            ["改善後の文章のみ", "改善前後を並べて表示", "変更点の解説付き"],
        )

    if st.button("校正・改善する", type="primary", use_container_width=True):
        if not text:
            st.warning("校正・改善したい文章を入力してください。")
            return

        output_instructions = {
            "改善後の文章のみ": "改善後の文章だけを出力してください。前置きや解説は不要です。",
            "改善前後を並べて表示": "「【改善前】」と「【改善後】」の見出しを付けて、改善前後の文章を並べて表示してください。",
            "変更点の解説付き": "改善後の文章を最初に表示し、その後「【変更点】」の見出しの下に何をどう改善したか箇条書きで説明してください。",
        }

        prompt = f"""あなたはプロの編集者・ライターです。以下の文章を指定の改善モードで校正・改善してください。

【改善モード】{mode}
【出力形式】{output_instructions[show_diff]}

【対象文章】
{text}

日本語で出力してください。"""

        st.divider()
        st.subheader("校正・改善結果")

        gen = stream_generate(prompt)
        if gen:
            output = st.write_stream(gen)
            if output:
                st.download_button(
                    label="テキストをダウンロード",
                    data=str(output),
                    file_name="proofread.txt",
                    mime="text/plain",
                )
