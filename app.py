import html
import os

import requests
import streamlit as st


def summarize(base_url, api_key, url="", text=""):
    """Call the Kaggle server. Returns (data, error_message)."""
    if not (base_url and api_key):
        return None, "Add the ngrok URL and API key first."
    try:
        res = requests.post(
            base_url.strip().rstrip("/") + "/summarize",
            headers={"Authorization": f"Bearer {api_key}", "ngrok-skip-browser-warning": "true"},
            json={"url": url, "text": text},
            timeout=900,
        )
        if res.status_code == 401:
            return None, "Wrong API key."
        if res.status_code == 400:
            return None, res.json()["detail"]
        res.raise_for_status()
        return res.json(), None
    except requests.Timeout:
        return None, "The server took too long. Try a shorter video."
    except (requests.RequestException, ValueError):
        return None, "Cannot reach the server. Check the notebook and the ngrok URL."


def show_summary(result):
    direction = "rtl" if result.get("lang") == "ar" else "ltr"
    st.markdown(f'<div dir="{direction}">{html.escape(result["summary"])}</div>', unsafe_allow_html=True)


st.set_page_config(page_title="Video Chat", page_icon="💬")
st.session_state.setdefault("history", [])

with st.sidebar:
    st.title("💬 Video Chat")
    base_url = os.environ.get("RAG_URL") or st.text_input("ngrok URL")
    api_key = os.environ.get("API_KEY") or st.text_input("API key", type="password")
    if st.button("New chat", use_container_width=True):
        st.session_state.history = []
        st.rerun()

with st.chat_message("assistant"):
    st.write("Send me a YouTube link, or paste the transcript itself, and I will summarize it.")

for i, (request, result) in enumerate(st.session_state.history):
    with st.chat_message("user"):
        st.text(request[:200])
    with st.chat_message("assistant"):
        show_summary(result)
        st.download_button("Download", result["summary"], "summary.txt", key=f"d{i}")

message = st.chat_input("YouTube link or transcript")
if message:
    with st.chat_message("user"):
        st.text(message[:200])
    is_link = message.strip().startswith("http")
    with st.chat_message("assistant"):
        with st.spinner("Watching the video for you..."):
            result, error = summarize(
                base_url, api_key,
                url=message.strip() if is_link else "",
                text="" if is_link else message,
            )
    if error:
        st.error(error)
    else:
        st.session_state.history.append((message, result))
        st.rerun()

