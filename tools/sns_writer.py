import streamlit as st
from utils.gemini import stream_generate


PLATFORM_SETTINGS = {
    "X（旧 Twitter）": {
        "char_limit": "140字以内",
        "tips": "短く端的に。ハッシュタグは2〜3個まで。",
    },
    "Instagram": {
        "char_limit": "2200字以内（推奨: 150〜300字）",
        "tips": "絵文字を適度に使い、ハッシュタグは最後にまとめて付ける。",
    },
    "LinkedIn": {
        "char_limit": "3000字以内（推奨: 200〜500字）",
        "tips": "プロフェッショナルなトーンで。業界への価値提供を意識する。",
    },
    "Facebook": {
        "char_limit": "63,206字以内（推奨: 100〜250字）",
        "tips": "親しみやすいトーンで。質問で読者を巻き込む。",
    },
    "Threads": {
        "char_limit": "500字以内",
        "tips": "カジュアルで会話的なトーン。日常の一コマや意見共有に向く。",
    },
}


def render_sns_writer():
    st.title("SNS 投稿文作成")
    st.caption("テーマとプラットフォームを選ぶだけで、最適化された投稿文を作成します。")

    col1, col2 = st.columns([2, 1])

    with col1:
        topic = st.text_area(
            "投稿のテーマ・内容 *",
            height=120,
            placeholder="例：新しいカフェをオープンします。場所は渋谷、コーヒーにこだわったお店です。",
        )

    with col2:
        platform = st.selectbox("プラットフォーム", list(PLATFORM_SETTINGS.keys()))
        tone = st.selectbox(
            "トーン",
            ["フレンドリー・親しみやすい", "プロフェッショナル", "ユーモラス・面白い", "感情的・共感を呼ぶ", "情報提供・教育的"],
        )

    settings = PLATFORM_SETTINGS[platform]
    st.info(f"**{platform}** ／ 文字数目安: {settings['char_limit']} ／ ポイント: {settings['tips']}")

    use_hashtags = st.checkbox("ハッシュタグを自動生成する", value=True)
    count = st.slider("生成するバリエーション数", min_value=1, max_value=5, value=3)

    if st.button("投稿文を作成", type="primary", use_container_width=True):
        if not topic:
            st.warning("投稿のテーマ・内容を入力してください。")
            return

        hashtag_instruction = (
            "投稿文の最後に関連するハッシュタグを付けてください。" if use_hashtags else "ハッシュタグは不要です。"
        )

        prompt = f"""あなたは SNS マーケティングの専門家です。以下の条件で {platform} 用の投稿文を {count} パターン作成してください。

【テーマ・内容】
{topic}

【プラットフォーム】{platform}（文字数: {settings['char_limit']}）
【トーン】{tone}
【ハッシュタグ】{hashtag_instruction}

各パターンは「--- パターン1 ---」のように区切って出力してください。
日本語で作成してください。"""

        st.divider()
        st.subheader("生成結果")

        gen = stream_generate(prompt)
        if gen:
            output = st.write_stream(gen)
            if output:
                st.download_button(
                    label="テキストをダウンロード",
                    data=str(output),
                    file_name="sns_posts.txt",
                    mime="text/plain",
                )
