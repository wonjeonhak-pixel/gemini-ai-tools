import streamlit as st
from utils.gemini import stream_generate


def render_email_reply():
    st.title("メール返信作成")
    st.caption("受信したメールと返信の要点を入力すると、適切な返信文を作成します。")

    received = st.text_area(
        "受信メールの内容 *",
        height=180,
        placeholder="ここに受信したメールの本文を貼り付けてください...",
    )

    col1, col2 = st.columns(2)

    with col1:
        intent = st.text_area(
            "返信の要点・伝えたいこと *",
            height=120,
            placeholder="例：来週木曜の打ち合わせに参加可能。場所はオフィスを希望。",
        )

    with col2:
        formality = st.selectbox(
            "丁寧度",
            ["ビジネス丁寧（上司・取引先向け）", "ビジネス標準（同僚向け）", "カジュアル（親しい相手向け）"],
        )
        language = st.selectbox("言語", ["日本語", "English"])

    if st.button("返信文を作成", type="primary", use_container_width=True):
        if not received or not intent:
            st.warning("受信メールと返信の要点を入力してください。")
            return

        prompt = f"""あなたはビジネスメールの専門家です。以下の情報をもとに、適切なメール返信文を作成してください。

【受信メール】
{received}

【返信で伝えたいこと】
{intent}

【丁寧度】
{formality}

【出力言語】
{language}

件名（Re: ...）から始めて、挨拶・本文・締めの言葉・署名（「〇〇より」）まで含む完全な返信メールを作成してください。
自然で読みやすい文章にしてください。"""

        st.divider()
        st.subheader("生成結果")

        gen = stream_generate(prompt)
        if gen:
            output = st.write_stream(gen)
            if output:
                st.download_button(
                    label="テキストをダウンロード",
                    data=str(output),
                    file_name="email_reply.txt",
                    mime="text/plain",
                )
