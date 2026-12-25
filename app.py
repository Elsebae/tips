import html

import requests
import streamlit as st

st.set_page_config(page_title="YouTube Summarizer", page_icon="🎬")


def call_api(method, base_url, path, api_key, **kwargs):
    """Call the Kaggle server. Returns (data, error_message)."""
    headers = {"Authorization": f"Bearer {api_key}", "ngrok-skip-browser-warning": "true"}
    try:
        res = requests.request(method, base_url.strip().rstrip("/") + path, headers=headers, **kwargs)
        if res.status_code == 401:
            return None, "Wrong API key. Use the same API_KEY as the Kaggle notebook."
        if res.status_code == 400:
            return None, res.json()["detail"]
        res.raise_for_status()
        return res.json(), None
    except requests.Timeout:
        return None, "The server took too long to answer. Try a shorter video."
    except (requests.RequestException, ValueError):
        return None, "Cannot reach the server. Check that the notebook is running and the URL is current."


with st.sidebar:
    st.header("Connection")
    base_url = st.text_input("ngrok URL", placeholder="https://xxxx.ngrok-free.app")
    api_key = st.text_input("API key", type="password")

st.title("🎬 YouTube Video Summarizer")
st.write("Get a short summary of an Arabic or English video from its link or its transcript.")

source = st.radio("Source", ["Video link", "Paste transcript"], horizontal=True)
url, text = "", ""
if source == "Video link":
    url = st.text_input("YouTube link", placeholder="https://youtu.be/...")
else:
    text = st.text_area("Transcript (Arabic or English)", height=220)

if st.button("Summarize", type="primary", use_container_width=True):
    st.session_state.pop("result", None)
    if not (url.strip() or text.strip()):
        st.warning("Add a video link or a transcript first.")
    elif not (base_url and api_key):
        st.warning("Add the ngrok URL and API key in the sidebar.")
    else:
        with st.spinner("Summarizing..."):
            data, error = call_api(
                "POST", base_url, "/summarize", api_key,
                json={"url": url.strip(), "text": text}, timeout=900,
            )
        if error:
            st.error(error)
        else:
            st.session_state.result = data

if "result" in st.session_state:
    result = st.session_state.result
    st.subheader("Summary")
    if result["lang"] == "ar":
        st.markdown(f'<div dir="rtl">{html.escape(result["summary"])}</div>', unsafe_allow_html=True)
    else:
        st.write(result["summary"])
    st.caption(f"Summarized from {result['words']:,} words.")
    st.download_button("Download summary", result["summary"], "summary.txt")
    with st.expander("Full transcript"):
        st.text_area("Transcript", result["transcript"], height=250, disabled=True, label_visibility="collapsed")
