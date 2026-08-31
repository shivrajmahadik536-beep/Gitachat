# 🕉️ GitaChat – Your AI Guide to the Bhagavad Gita

A clean, distraction-free, 100% Pure Python web application powered by **Google Gemini Version 3 AI** and **Streamlit**.

## 🌐 Supported Languages
- 🇬🇧 **English**
- 🇮🇳 **Hindi (हिन्दी)**
- 🚩 **Marathi (मराठी)**

## 🤖 Gemini Version 3 Powered
- Primary background engines: **Gemini 3.1 Pro Preview** (`gemini-3.1-pro-preview`), **Gemini 3.0 Flash** (`gemini-3.0-flash`), **Gemini 3 Flash** (`gemini-3-flash`), **Gemini 3 Pro** (`gemini-3-pro`).
- Automatic fallback to Gemini 2.5 Flash / 1.5 Flash if needed.
- Zero UI clutter: keys & models are handled seamlessly in the background.

## 🚀 How to Run

1. Open `http://localhost:8501` in your browser.
2. (Optional) Put your API Key in `.streamlit/secrets.toml`:
   ```toml
   GEMINI_API_KEY = "AIzaSy..."
   ```
3. Or run via terminal:
   ```bash
   python -m streamlit run app.py
   ```
