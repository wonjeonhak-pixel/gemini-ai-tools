import os
from typing import Generator

import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"


def _get_api_key() -> str:
    return st.session_state.get("gemini_api_key") or os.getenv("GEMINI_API_KEY", "")


def get_model() -> genai.GenerativeModel | None:
    api_key = _get_api_key()
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(MODEL_NAME)


def stream_generate(prompt: str) -> Generator[str, None, None] | None:
    model = get_model()
    if not model:
        st.error("サイドバーから Gemini API キーを設定してください。")
        return None
    try:
        response = model.generate_content(prompt, stream=True)
        for chunk in response:
            if chunk.text:
                yield chunk.text
    except Exception as e:
        st.error(f"生成中にエラーが発生しました: {e}")
        return None
