import streamlit as st
import os
import json
import urllib.request
import urllib.error

st.set_page_config(
    page_title="GitaChat - Your AI Guide to the Bhagavad Gita",
    page_icon="🕉️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for a Clean, Serene Interface
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #D97706;
        text-align: center;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #6B7280;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    .shloka-box {
        background-color: #FEF3C7;
        border-left: 4px solid #D97706;
        padding: 14px 18px;
        border-radius: 6px;
        margin-bottom: 15px;
        color: #78350F;
        font-family: Georgia, serif;
    }
</style>
""", unsafe_allow_html=True)

# Function to get API key automatically from background sources
def get_background_api_key() -> str:
    # 1. Streamlit Secrets
    if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
        key = str(st.secrets["GEMINI_API_KEY"]).strip()
        if key:
            return key
            
    # 2. Environment Variable
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key

    # 3. Local .env or config file in background
    for filename in [".env", "config.json"]:
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    content = f.read()
                    if filename.endswith(".json"):
                        data = json.loads(content)
                        if "GEMINI_API_KEY" in data:
                            return data["GEMINI_API_KEY"].strip()
                    else:
                        for line in content.splitlines():
                            if line.startswith("GEMINI_API_KEY="):
                                return line.split("=", 1)[1].strip().strip('"').strip("'")
            except Exception:
                pass
                
    return st.session_state.get("runtime_api_key", "")

# Localization Dictionary
LANG_TEXTS = {
    "English": {
        "title": "🕉️ GitaChat",
        "subtitle": "Your AI Guide to the Bhagavad Gita — Practical Wisdom & Life Lessons",
        "settings": "Settings & Language",
        "select_lang": "Preferred Language / भाषा निवडा",
        "quick_topics": "📖 Quick Life Topics",
        "topic_1": "How can Bhagavad Gita help me overcome stress and anxiety?",
        "topic_2": "How do I control my restless mind and build focus according to the Gita?",
        "topic_3": "What does Krishna say about resolving moral confusion and doing duty?",
        "topic_4": "How can I overcome self-doubt and build inner strength and confidence?",
        "tab_chat": "💬 Gita AI Chat",
        "tab_explorer": "📜 18 Chapters Analysis",
        "tab_verses": "✨ Key Shlokas & Search",
        "tab_about": "ℹ️ Project Synopsis",
        "chat_welcome": "Namaste! 🙏 I am GitaChat. Ask me anything about life challenges, decision-making, inner peace, or Bhagavad Gita shlokas and chapters in English, Hindi, or Marathi.",
        "chat_input_placeholder": "Ask your question to Lord Krishna's wisdom...",
        "thinking": "Consulting Bhagavad Gita wisdom...",
        "select_chap": "Select Chapter",
        "summarize_btn": "Explain Chapter {num} with Gita AI",
        "search_verse_label": "Search or Ask about any specific Shloka",
        "search_verse_placeholder": "e.g. Chapter 2 Verse 47 or कर्मण्येवाधिकारस्ते",
        "search_verse_btn": "Explain Verse with Gita AI",
        "footer": "Indira University, Pune • B.Sc. (AI & ML / DS) Mini Project"
    },
    "Hindi (हिन्दी)": {
        "title": "🕉️ गीता चैट (GitaChat)",
        "subtitle": "श्रीमद्भगवद्गीता का वास्तविक AI मार्गदर्शक — व्यावहारिक ज्ञान और जीवन सूत्र",
        "settings": "सेटिंग्स और भाषा",
        "select_lang": "भाषा चुनें (Language)",
        "quick_topics": "📖 त्वरित जीवन मार्गदर्शन",
        "topic_1": "भगवद्गीता के अनुसार तनाव और मानसिक चिंता से कैसे मुक्त हों?",
        "topic_2": "चंचल मन को कैसे नियंत्रित करें और पढ़ाई/काम में एकाग्रता कैसे बढ़ाएं?",
        "topic_3": "कठिन निर्णयों और असमंजस में श्रीकृष्ण क्या मार्गदर्शन देते हैं?",
        "topic_4": "आत्म-संदेह दूर कर अटूट आत्मविश्वास और आंतरिक बल कैसे पाएं?",
        "tab_chat": "💬 गीता AI संवाद",
        "tab_explorer": "📜 18 अध्याय AI विश्लेषण",
        "tab_verses": "✨ श्लोक ज्ञान व व्याख्या",
        "tab_about": "ℹ️ प्रोजेक्ट विवरण",
        "chat_welcome": "नमस्ते! 🙏 मैं गीताचैट हूँ। आप मुझसे जीवन की दुविधाओं, तनाव, कर्तव्य, या किसी भी अध्याय और श्लोक के बारे में हिन्दी, मराठी या अंग्रेजी में प्रश्न पूछ सकते हैं।",
        "chat_input_placeholder": "भगवान श्रीकृष्ण के ज्ञान से अपना प्रश्न पूछें...",
        "thinking": "भगवद्गीता से मार्गदर्शन तैयार किया जा रहा है...",
        "select_chap": "अध्याय चुनें",
        "summarize_btn": "अध्याय {num} का गहन AI विश्लेषण प्राप्त करें",
        "search_verse_label": "किसी विशेष श्लोक का अर्थ और व्याख्या खोजें",
        "search_verse_placeholder": "उदा. अध्याय २ श्लोक ४७ या यदा यदा हि धर्मस्य",
        "search_verse_btn": "श्लोक की व्याख्या प्राप्त करें",
        "footer": "इंदिरा यूनिवर्सिटी, पुणे • बी.एससी. (AI & ML / DS) मिनी प्रोजेक्ट"
    },
    "Marathi (मराठी)": {
        "title": "🕉️ गीता चॅट (GitaChat)",
        "subtitle": "श्रीमद्भगवद्गीतेचा खरा AI मार्गदर्शक — व्यावहारिक ज्ञान आणि जीवन मार्गदर्शन",
        "settings": "सेटिंग्ज आणि भाषा",
        "select_lang": "भाषा निवडा (Language)",
        "quick_topics": "📖 महत्त्वाचे जीवनविषयक प्रश्न",
        "topic_1": "भगवद्गीतेच्या आधारे ताणतणाव आणि भीती कशी दूर करावी?",
        "topic_2": "चंचल मनावर ताबा कसा मिळवावा आणि अभ्यासात एकाग्रता कशी वाढवावी?",
        "topic_3": "कठीण प्रसंगी योग्य निर्णय कसा घ्यावा व कर्तव्य कसे ओळखावे?",
        "topic_4": "स्वतःवरील अविश्वास दूर करून दृढ आत्मविश्वास कसा मिळवावा?",
        "tab_chat": "💬 गीता AI संवाद",
        "tab_explorer": "📜 १८ अध्याय AI विश्लेषण",
        "tab_verses": "✨ श्लोक ज्ञान व शोध",
        "tab_about": "ℹ️ प्रकल्पाची माहिती",
        "chat_welcome": "नमस्कार! 🙏 मी गीताचॅट आहे. तुम्ही मला जीवनातील अडचणी, ताणतणाव, एकाग्रता किंवा गीतेतील कोणत्याही श्लोकाविषयी मराठी, हिंदी किंवा इंग्रजीत प्रश्न विचारू शकता.",
        "chat_input_placeholder": "श्रीकृष्णांच्या शिकवणीतून मार्गदर्शन मिळवण्यासाठी प्रश्न विचारा...",
        "thinking": "गीतेच्या विचारांचे चिंतन करून उत्तर तयार होत आहे...",
        "select_chap": "अध्याय निवडा",
        "summarize_btn": "अध्याय {num} चे सविस्तर AI विश्लेषण घ्या",
        "search_verse_label": "विशिष्ट श्लोकाचा अर्थ आणि जीवनातील उपयोग शोधा",
        "search_verse_placeholder": "उदा. अध्याय २ श्लोक ४७ किंवा कर्मण्येवाधिकारस्ते",
        "search_verse_btn": "श्लोकाचे सविस्तर स्पष्टीकरण घ्या",
        "footer": "इंदिरा युनिव्हर्सिटी, पुणे • बी.एस्सी. (AI & ML / DS) मिनी प्रोजेक्ट"
    }
}

# 18 Chapters Names
CHAPTER_TITLES = {
    1: {"en": "Arjuna Vishada Yoga", "hi": "अर्जुनविषादयोग", "mr": "अर्जुनविषाद योग"},
    2: {"en": "Sankhya Yoga", "hi": "सांख्ययोग", "mr": "सांख्य योग"},
    3: {"en": "Karma Yoga", "hi": "कर्मयोग", "mr": "कर्म योग"},
    4: {"en": "Jnana Karma Sanyasa Yoga", "hi": "ज्ञानकर्मसंन्यासयोग", "mr": "ज्ञानकर्मसंन्यास योग"},
    5: {"en": "Karma Sanyasa Yoga", "hi": "कर्मसंन्यासयोग", "mr": "कर्मसंन्यास योग"},
    6: {"en": "Dhyana Yoga", "hi": "ध्यानयोग", "mr": "ध्यान योग"},
    7: {"en": "Jnana Vijnana Yoga", "hi": "ज्ञानविज्ञानयोग", "mr": "ज्ञानविज्ञान योग"},
    8: {"en": "Akshara Brahma Yoga", "hi": "अक्षरब्रह्मयोग", "mr": "अक्षरब्रह्म योग"},
    9: {"en": "Raja Vidya Raja Guhya Yoga", "hi": "राजविद्याराजगुह्ययोग", "mr": "राजविद्याराजगुह्य योग"},
    10: {"en": "Vibhuti Yoga", "hi": "विभूतियोग", "mr": "विभूती योग"},
    11: {"en": "Vishwarupa Darshana Yoga", "hi": "विश्वरूपदर्शनयोग", "mr": "विश्वरूपदर्शन योग"},
    12: {"en": "Bhakti Yoga", "hi": "भक्तियोग", "mr": "भक्ती योग"},
    13: {"en": "Kshetra Kshetrajna Vibhaga Yoga", "hi": "क्षेत्रक्षेत्रज्ञविभागयोग", "mr": "क्षेत्रक्षेत्रज्ञविभाग योग"},
    14: {"en": "Gunatraya Vibhaga Yoga", "hi": "गुणत्रयविभागयोग", "mr": "गुणत्रयविभाग योग"},
    15: {"en": "Purushottama Yoga", "hi": "पुरुषोत्तमयोग", "mr": "पुरुषोत्तम योग"},
    16: {"en": "Daivasura Sampad Vibhaga Yoga", "hi": "दैवासुरसम्पद्विभागयोग", "mr": "दैवासुरसंपद्विभाग योग"},
    17: {"en": "Shraddhatraya Vibhaga Yoga", "hi": "श्रद्धात्रयविभागयोग", "mr": "श्रद्धात्रयविभाग योग"},
    18: {"en": "Moksha Sanyasa Yoga", "hi": "मोक्षसंन्यासयोग", "mr": "मोक्षसंन्यास योग"}
}

# Dynamically discover active models from user's account to prevent 404 errors
@st.cache_data(ttl=300, show_spinner=False)
def get_active_models_for_key(api_key: str) -> list:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key.strip()}"
    try:
        req = urllib.request.Request(url, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            models = []
            for m in data.get("models", []):
                methods = m.get("supportedGenerationMethods", [])
                if "generateContent" in methods:
                    name = m.get("name", "").replace("models/", "")
                    if "gemini" in name and not any(x in name for x in ["vision", "embedding", "aqa", "realtime", "imagen", "tts", "audio"]):
                        models.append(name)
            if models:
                # Sort: Prioritize Gemini 3 series first, then flash/pro
                models.sort(key=lambda x: (
                    0 if "3" in x else (1 if "2.5" in x else 2),
                    0 if "flash" in x else 1
                ))
                return models
    except Exception:
        pass
    return ["gemini-3.1-pro-preview", "gemini-3.0-flash", "gemini-2.5-flash"]

# Automated Background API Execution with Auto-Fallback
def execute_gemini_query(prompt: str, language: str, chat_history: list = None) -> str:
    api_key = get_background_api_key()
    if not api_key:
        return """⚠️ **API Key Setup Needed**: 
Please set your Gemini API Key in the background:
- In `.streamlit/secrets.toml` as `GEMINI_API_KEY = "AIzaSy..."`
- Or as an environment variable `GEMINI_API_KEY`
- Or enter it in the sidebar once to store in background session.
"""

    system_instruction = f"""You are 'GitaChat' (GitaGPT), an AI spiritual and life guide deeply rooted in the authentic wisdom of the Shrimad Bhagavad Gita.
Answer user queries strictly and fluently in {language}.
Structure your response:
1. 🕉️ **Bhagavad Gita Perspective & Philosophy**: Core teachings of Krishna.
2. 📜 **Specific Shloka Reference (Chapter & Verse)**: Quote the Sanskrit shloka with translation in {language}.
3. 🎯 **Practical Life Application**: Realistic guidance for daily modern life (studies, work, decision making, mental resilience).
Tone: Compassionate, respectful, serene, and clear."""

    # Build payload
    contents = []
    if chat_history:
        for item in chat_history[-6:]:
            role = "user" if item["role"] == "user" else "model"
            contents.append({"role": role, "parts": [{"text": item["content"]}]})
            
    contents.append({"role": "user", "parts": [{"text": prompt}]})

    payload = {
        "system_instruction": {"parts": [{"text": system_instruction}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.6, "topP": 0.95}
    }

    # Dynamically fetch valid models from Google API
    models_to_try = get_active_models_for_key(api_key)
    
    last_err = ""
    for model_name in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode('utf-8'),
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                if "candidates" in result and result["candidates"]:
                    candidate = result["candidates"][0]
                    parts = candidate.get("content", {}).get("parts", [])
                    if parts and "text" in parts[0]:
                        return parts[0]["text"]
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            last_err = f"Model '{model_name}' (HTTP {e.code}): {error_body}"
            if e.code in [400, 401, 403]:
                break
        except Exception as e:
            last_err = f"Model '{model_name}': {str(e)}"

    return f"❌ **Error generating response**: {last_err}"

# Clean Sidebar (Zero Technical Clutter)
with st.sidebar:
    st.title("🌐 Settings")
    selected_language = st.selectbox(
        "Language / भाषा निवडा",
        ["English", "Hindi (हिन्दी)", "Marathi (मराठी)"],
        index=0
    )
    L = LANG_TEXTS[selected_language]

    # Optional one-time background key setup if not configured in secrets
    if not get_background_api_key():
        with st.expander("🔑 One-Time Background Setup", expanded=True):
            temp_key = st.text_input("Enter Gemini API Key", type="password", placeholder="AIzaSy...")
            if temp_key:
                st.session_state["runtime_api_key"] = temp_key.strip()
                st.success("Configured in background! ✅")
                st.rerun()

    st.markdown("---")
    st.subheader(L["quick_topics"])
    topic_1 = st.button("🧘 " + L["topic_1"], use_container_width=True)
    topic_2 = st.button("🎯 " + L["topic_2"], use_container_width=True)
    topic_3 = st.button("⚖️ " + L["topic_3"], use_container_width=True)
    topic_4 = st.button("🔥 " + L["topic_4"], use_container_width=True)

    st.markdown("---")
    st.caption(L["footer"])

# Main Header
st.markdown(f'<div class="main-header">{L["title"]}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="sub-header">{L["subtitle"]}</div>', unsafe_allow_html=True)

# Tabs
tab_chat, tab_explorer, tab_verses, tab_about = st.tabs([
    L["tab_chat"], 
    L["tab_explorer"], 
    L["tab_verses"], 
    L["tab_about"]
])

# Tab 1: Live AI Chat
with tab_chat:
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": L["chat_welcome"]}
        ]

    # Quick Topic handlers
    triggered_prompt = None
    if topic_1:
        triggered_prompt = L["topic_1"]
    elif topic_2:
        triggered_prompt = L["topic_2"]
    elif topic_3:
        triggered_prompt = L["topic_3"]
    elif topic_4:
        triggered_prompt = L["topic_4"]

    if triggered_prompt:
        st.session_state.messages.append({"role": "user", "content": triggered_prompt})
        with st.chat_message("user"):
            st.markdown(triggered_prompt)
        with st.chat_message("assistant"):
            with st.spinner(L["thinking"]):
                resp = execute_gemini_query(triggered_prompt, selected_language, st.session_state.messages[:-1])
                st.markdown(resp)
                st.session_state.messages.append({"role": "assistant", "content": resp})

    # Render History
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Live Input
    if user_prompt := st.chat_input(L["chat_input_placeholder"]):
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)
        with st.chat_message("assistant"):
            with st.spinner(L["thinking"]):
                response_text = execute_gemini_query(user_prompt, selected_language, st.session_state.messages[:-1])
                st.markdown(response_text)
                st.session_state.messages.append({"role": "assistant", "content": response_text})

# Tab 2: 18 Chapters Analysis
with tab_explorer:
    st.subheader(f"📖 {L['tab_explorer']}")
    col1, col2 = st.columns([1, 2])
    with col1:
        if "मराठी" in selected_language:
            format_fn = lambda x: f"अध्याय {x}: {CHAPTER_TITLES[x]['mr']}"
        elif "हिन्दी" in selected_language:
            format_fn = lambda x: f"अध्याय {x}: {CHAPTER_TITLES[x]['hi']}"
        else:
            format_fn = lambda x: f"Chapter {x}: {CHAPTER_TITLES[x]['en']}"
            
        chap_num = st.selectbox(L["select_chap"], options=list(CHAPTER_TITLES.keys()), format_func=format_fn)
        selected_titles = CHAPTER_TITLES[chap_num]
    
    with col2:
        st.markdown(f"### Chapter {chap_num}: {selected_titles['en']} | {selected_titles['hi']} | {selected_titles['mr']}")
        
        btn_label = L["summarize_btn"].format(num=chap_num)
        if st.button(btn_label, use_container_width=True):
            summary_prompt = f"Provide an in-depth analysis of Chapter {chap_num} ({selected_titles['en']}) of Bhagavad Gita in {selected_language}. Include: 1. Core theme and narrative background, 2. Most crucial shlokas with Sanskrit and explanation, 3. Practical life lessons for modern living."
            with st.spinner(L["thinking"]):
                ai_chapter_analysis = execute_gemini_query(summary_prompt, selected_language)
                st.markdown(ai_chapter_analysis)

# Tab 3: Shloka Lookup & Live Analysis
with tab_verses:
    st.subheader(f"✨ {L['tab_verses']}")
    st.markdown(f"**{L['search_verse_label']}**")
    shloka_input = st.text_input("Shloka / Verse Query", placeholder=L["search_verse_placeholder"])
    
    if st.button(L["search_verse_btn"]):
        if shloka_input:
            prompt_verse = f"Find and explain in detail this Shloka/teaching from the Bhagavad Gita: '{shloka_input}' in {selected_language}. Provide the exact Sanskrit verse, word-by-word meaning, philosophical message, and how one can apply this lesson today."
            with st.spinner(L["thinking"]):
                verse_analysis = execute_gemini_query(prompt_verse, selected_language)
                st.markdown(verse_analysis)
        else:
            st.info("Please enter a verse number, keyword, or Sanskrit line above.")

# Tab 4: Project Info
with tab_about:
    st.subheader(L["tab_about"])
    st.markdown("""
    - **Project Title:** GitaChat – Your AI Guide to the Bhagavad Gita (GitaGPT)
    - **Institution:** Indira University, Pune (School of Information Technology)
    - **Class:** B.Sc. (AI & ML / DS) — Semester III
    - **Architecture:** 100% Pure Python (Streamlit)
    - **AI Engine:** Google Gemini AI (Automated background models & failover)
    - **Languages Supported:** English, Hindi (हिन्दी), Marathi (मराठी)
    - **Zero UI Clutter:** API keys and model configurations are completely automated in the background.
    """)
