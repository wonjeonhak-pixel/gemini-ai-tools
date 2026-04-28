import streamlit as st

from tools.blog_writer import render_blog_writer
from tools.email_reply import render_email_reply
from tools.summarizer import render_summarizer
from tools.sns_writer import render_sns_writer
from tools.proofreader import render_proofreader
from tools.title_generator import render_title_generator

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---- サイドバー ----
with st.sidebar:
    st.markdown("## ✍️ AI ライティングツール")
    st.caption("Powered by Gemini")
    st.divider()

    api_key = st.text_input(
        "Gemini API キー",
        type="password",
        placeholder="AIza...",
        help="Google AI Studio（aistudio.google.com）から取得できます。",
        key="gemini_api_key",
    )

    if api_key:
        st.success("APIキー設定済み", icon="✅")
    else:
        st.warning("APIキーを入力してください", icon="🔑")

    st.divider()
    st.markdown("**ツールを選択**")

    TOOLS = {
        "📝  ブログ記事生成": render_blog_writer,
        "📧  メール返信作成": render_email_reply,
        "📋  文章要約": render_summarizer,
        "📱  SNS 投稿文作成": render_sns_writer,
        "✏️  文章校正・改善": render_proofreader,
        "💡  タイトル・見出し生成": render_title_generator,
    }

    selected = st.radio(
        label="ツール選択",
        options=list(TOOLS.keys()),
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("APIキーはセッション内のみ保持され、外部に送信されることはありません。")

# ---- メインコンテンツ ----
TOOLS[selected]()
