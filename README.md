# YouTube Video Summarizer

Summarizes Arabic and English YouTube videos: `facebook/bart-large-cnn` for English and `malmarjeh/mbert2mbert-arabic-text-summarization` for Arabic.

```
Streamlit  ->  ngrok  ->  FastAPI on Kaggle (transcript + BART)
```

## Run
1. Import `kaggle_server.ipynb` on Kaggle. Turn on GPU T4 x2 and Internet.
2. Add the secrets `NGROK_TOKEN` and `API_KEY`, run all cells and copy the public URL.
3. On your PC: `pip install -r requirements.txt` then `streamlit run app.py`.
4. Paste the URL and API key in the sidebar.

If YouTube blocks the server, use **Paste transcript** in the app.
