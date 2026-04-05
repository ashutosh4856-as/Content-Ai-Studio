"""
╔══════════════════════════════════════════════════════════════════╗
║         All-in-One AI Content Studio  ·  v2.0                   ║
║         Built with Python + Streamlit + OpenRouter               ║
║                                                                  ║
║  NEW in v2.0:                                                    ║
║    ✅ Auto-Login via os.environ / Replit Secrets                 ║
║    ✅ Content History (session भर के सभी outputs)               ║
║    ✅ Smart Actions — Download .txt + Copy button                ║
╚══════════════════════════════════════════════════════════════════╝

Author  : Senior Full-Stack Python Developer
Model   : google/gemini-2.0-flash-exp:free  (via OpenRouter)
Deploy  : Replit / Streamlit Cloud / Local
"""

import streamlit as st
import requests
import json
import os               # Auto-Login के लिए — environment variables पढ़ने हेतु
import datetime         # History timestamps के लिए

# ─────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_NAME         = "google/gemini-2.0-flash-exp:free"

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG  (हमेशा सबसे पहले call होना चाहिए)
# ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="✨ AI Content Studio",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# CUSTOM CSS — Dark Glassmorphism Theme (mobile-friendly)
# ─────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: #0a0a0f;
    color: #e8e8f0;
}
.stApp {
    background: linear-gradient(135deg, #0a0a0f 0%, #0d0d1a 40%, #0a0f1a 100%);
    min-height: 100vh;
}

/* ── Hero Banner ── */
.hero-banner {
    background: linear-gradient(90deg, #1a0533 0%, #0d1a33 50%, #1a1a0d 100%);
    border: 1px solid rgba(147,51,234,0.4);
    border-radius: 16px;
    padding: 1.6rem 2rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle at 30% 50%, rgba(147,51,234,0.08) 0%, transparent 60%),
                radial-gradient(circle at 70% 50%, rgba(59,130,246,0.06) 0%, transparent 60%);
    animation: bgpulse 6s ease-in-out infinite alternate;
}
@keyframes bgpulse { from{transform:scale(1)} to{transform:scale(1.05)} }
.hero-title {
    font-size: clamp(1.5rem, 4vw, 2.3rem);
    font-weight: 800;
    background: linear-gradient(90deg, #c084fc, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    position: relative;
    z-index: 1;
}
.hero-subtitle {
    color: rgba(200,200,230,0.65);
    font-size: clamp(0.68rem, 2vw, 0.88rem);
    margin-top: 0.3rem;
    font-family: 'Space Mono', monospace;
    position: relative;
    z-index: 1;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(12, 8, 25, 0.97) !important;
    border-right: 1px solid rgba(147,51,234,0.2);
}
[data-testid="stSidebar"] * { color: #e8e8f0 !important; }

/* ── Inputs ── */
textarea, input[type="text"], input[type="password"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(147,51,234,0.3) !important;
    border-radius: 10px !important;
    color: #e8e8f0 !important;
    font-family: 'Syne', sans-serif !important;
    transition: border-color 0.3s, box-shadow 0.3s;
}
textarea:focus, input:focus {
    border-color: rgba(147,51,234,0.75) !important;
    box-shadow: 0 0 0 3px rgba(147,51,234,0.12) !important;
}

/* ── Selectbox ── */
.stSelectbox > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(147,51,234,0.3) !important;
    border-radius: 10px !important;
    color: #e8e8f0 !important;
}

/* ── Buttons ── */
.stButton > button {
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    transition: all 0.25s ease !important;
    border: none !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(124,58,237,0.5) !important;
}
.stButton > button:active { transform: translateY(0) !important; }
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #7c3aed, #2563eb) !important;
    color: #fff !important;
    box-shadow: 0 4px 18px rgba(124,58,237,0.4) !important;
    padding: 0.8rem 1.2rem !important;
    font-size: 1rem !important;
    width: 100% !important;
}

/* ── Download button ── */
.stDownloadButton > button {
    background: rgba(5,150,105,0.15) !important;
    border: 1px solid rgba(5,150,105,0.4) !important;
    color: #6ee7b7 !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    width: 100% !important;
    transition: all 0.25s !important;
}
.stDownloadButton > button:hover {
    background: rgba(5,150,105,0.28) !important;
    transform: translateY(-2px) !important;
}

/* ── Output Card ── */
.output-card {
    background: rgba(255,255,255,0.028);
    border: 1px solid rgba(147,51,234,0.22);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin-top: 0.8rem;
    backdrop-filter: blur(12px);
    position: relative;
    word-break: break-word;
}
.output-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #7c3aed, #2563eb, #059669);
    border-radius: 14px 14px 0 0;
}
.output-label {
    font-size: 0.68rem;
    font-family: 'Space Mono', monospace;
    color: rgba(192,132,252,0.7);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.75rem;
}

/* ── Tag pills ── */
.tag-pill {
    display: inline-block;
    padding: 0.18rem 0.65rem;
    border-radius: 999px;
    font-size: 0.68rem;
    font-family: 'Space Mono', monospace;
    margin-right: 0.35rem;
    margin-bottom: 0.35rem;
    white-space: nowrap;
}
.tag-tone { background:rgba(124,58,237,0.18); border:1px solid rgba(124,58,237,0.4); color:#c084fc; }
.tag-lang { background:rgba(37,99,235,0.18);  border:1px solid rgba(37,99,235,0.4);  color:#93c5fd; }
.tag-type { background:rgba(5,150,105,0.18);  border:1px solid rgba(5,150,105,0.4);  color:#6ee7b7; }

/* ── Info / Success / Error boxes ── */
.info-box {
    background: rgba(37,99,235,0.1);
    border: 1px solid rgba(37,99,235,0.35);
    border-radius: 10px;
    padding: 0.8rem 1.1rem;
    margin: 0.6rem 0;
    font-size: 0.85rem;
    line-height: 1.5;
}
.success-box {
    background: rgba(5,150,105,0.1);
    border: 1px solid rgba(5,150,105,0.35);
    border-radius: 10px;
    padding: 0.8rem 1.1rem;
    margin: 0.6rem 0;
    font-size: 0.85rem;
}
.error-box {
    background: rgba(220,38,38,0.1);
    border: 1px solid rgba(220,38,38,0.35);
    border-radius: 10px;
    padding: 0.8rem 1.1rem;
    margin: 0.6rem 0;
    font-size: 0.85rem;
    line-height: 1.5;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03) !important;
    border-radius: 10px !important;
    border: 1px solid rgba(147,51,234,0.18) !important;
    gap: 0.2rem;
    padding: 0.2rem;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    color: rgba(200,200,230,0.55) !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.4rem 1rem !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(124,58,237,0.25) !important;
    color: #c084fc !important;
}
.stTabs [data-baseweb="tab-panel"] { padding-top: 1rem !important; }

/* ── Divider ── */
hr { border-color: rgba(147,51,234,0.12) !important; }

/* ── Footer ── */
.footer {
    text-align: center;
    font-family: 'Space Mono', monospace;
    font-size: 0.68rem;
    color: rgba(200,200,230,0.28);
    margin-top: 2.5rem;
    padding-top: 1.2rem;
    border-top: 1px solid rgba(147,51,234,0.1);
}

/* ── Mobile ── */
@media (max-width: 768px) {
    .output-card { padding: 1rem; }
    .hero-banner { padding: 1.2rem; }
    .stButton > button { font-size: 0.88rem !important; }
}
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# FEATURE 1 — AUTO-LOGIN via os.environ
# ═══════════════════════════════════════════════════════════════

def load_api_key_from_env() -> str:
    """
    Replit Secrets या system environment से API Key automatically load करता है।

    कैसे काम करता है:
      - Replit पर: Sidebar में 🔒 "Secrets" tab खोलो।
        Key: OPENROUTER_API_KEY, Value: sk-or-v1-...
        Replit automatically os.environ में inject करता है।
      - Local पर: terminal में चलाओ:
        export OPENROUTER_API_KEY=sk-or-v1-yourkey
      - अगर key environment में नहीं है → "" return होगा,
        तब यूजर sidebar में manually enter करेगा।

    Returns:
        str : API Key string, या "" अगर set नहीं है
    """
    return os.environ.get("OPENROUTER_API_KEY", "")


# ═══════════════════════════════════════════════════════════════
# HELPER — PROMPT BUILDER
# ═══════════════════════════════════════════════════════════════

def build_prompt(content_type: str, topic: str, tone: str, language: str, extra: str) -> str:
    """
    AI के लिए detailed structured prompt बनाता है।

    Parameters:
        content_type : Blog Post / Tweet Thread / Ad Copy, etc.
        topic        : यूजर का दिया हुआ टॉपिक
        tone         : Funny / Serious / Professional
        language     : Hindi / English / Hinglish
        extra        : Optional extra instructions

    Returns:
        str : Complete formatted prompt
    """
    type_instructions = {
        "📝 Blog Post":        "एक detailed, engaging blog post लिखो (400-600 words) — headings और subheadings के साथ।",
        "🐦 Tweet Thread":     "5-7 tweets का एक viral thread लिखो। हर tweet numbered हो। Hashtags ज़रूर जोड़ो।",
        "📢 Ad Copy":          "एक compelling advertisement copy लिखो — Headline, Tagline, Body copy और CTA के साथ।",
        "📧 Email Newsletter": "एक professional email newsletter लिखो — Subject line, Greeting, Body, और Sign-off के साथ।",
        "🎬 YouTube Script":   "एक YouTube video script लिखो — Hook (0-30 sec), Main content, और strong CTA ending के साथ।",
        "💡 Instagram Caption":"3 अलग-अलग viral Instagram captions लिखो — Emojis, Hashtags, और Call-to-action के साथ।",
    }
    tone_desc = {
        "😄 Funny":       "हास्यरस से भरपूर, witty, light-hearted — memes/puns की style में",
        "🎯 Serious":      "गंभीर, thoughtful, in-depth analysis के साथ",
        "💼 Professional": "formal, polished, business-appropriate language में",
    }
    lang_instruction = {
        "🇮🇳 Hindi":   "पूरा content शुद्ध हिंदी में लिखो।",
        "🇺🇸 English": "Write the entire content in English.",
        "🤝 Hinglish": "Hinglish में लिखो — Hindi और English का casual social-media-style मिश्रण।",
    }

    extra_line = f"📋 Extra Instructions: {extra.strip()}" if extra.strip() else ""

    return f"""तुम एक world-class content creator हो।

📌 Task: {type_instructions.get(content_type, 'Content लिखो।')}
🎯 Topic: {topic}
🎭 Tone/Style: {tone_desc.get(tone, tone)}
🌐 Language: {lang_instruction.get(language, language)}
{extra_line}

अब directly content लिखना शुरू करो — कोई preamble मत दो जैसे 'ज़रूर!' या 'Sure!'।
"""


# ═══════════════════════════════════════════════════════════════
# HELPER — API CALLER WITH FULL ERROR HANDLING
# ═══════════════════════════════════════════════════════════════

def call_openrouter_api(api_key: str, prompt: str) -> tuple[bool, str]:
    """
    OpenRouter API को call करके AI का response लाता है।

    Parameters:
        api_key : OpenRouter API Key
        prompt  : AI को भेजा जाने वाला prompt

    Returns:
        (True,  content_string) → success
        (False, error_message)  → failure

    HTTP Error Codes handled:
        401 → Invalid key
        429 → Rate limit
        402 → No credits
        5xx → Server down
    Network errors:
        ConnectionError, Timeout, RequestException
    Parse errors:
        KeyError, IndexError, JSONDecodeError
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type":  "application/json",
        "HTTP-Referer":  "https://ai-content-studio.replit.app",
        "X-Title":       "AI Content Studio v2",
    }
    payload = {
        "model":       MODEL_NAME,
        "messages":    [{"role": "user", "content": prompt}],
        "temperature": 0.85,
        "max_tokens":  2048,
    }

    try:
        response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=35)

        if response.status_code == 200:
            return True, response.json()["choices"][0]["message"]["content"]

        error_map = {
            401: "❌ **Invalid API Key!** कृपया OpenRouter API Key check करें।\n\n👉 Key लें: https://openrouter.ai/keys",
            429: "⚠️ **Rate Limit पहुँच गया!** कुछ देर बाद try करें।",
            402: "💳 **Insufficient Credits!** OpenRouter account में credits add करें।",
        }
        if response.status_code in error_map:
            return False, error_map[response.status_code]
        if response.status_code >= 500:
            return False, f"🔧 **Server Error ({response.status_code})** — OpenRouter temporarily down है।"

        try:
            err_msg = response.json().get("error", {}).get("message", "Unknown error")
        except Exception:
            err_msg = response.text[:250]
        return False, f"❌ **API Error ({response.status_code}):** {err_msg}"

    except requests.exceptions.ConnectionError:
        return False, "🌐 **No Internet Connection!** अपना internet check करें।"
    except requests.exceptions.Timeout:
        return False, "⏱️ **Request Timeout!** API respond नहीं कर रहा। दोबारा try करें।"
    except requests.exceptions.RequestException as e:
        return False, f"🚨 **Network Error:** {str(e)}"
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        return False, f"🔍 **Parse Error:** Unexpected API response। Error: {str(e)}"


# ═══════════════════════════════════════════════════════════════
# HELPER — INPUT VALIDATOR
# ═══════════════════════════════════════════════════════════════

def validate_inputs(api_key: str, topic: str) -> tuple[bool, str]:
    """
    Generate button दबाने से पहले user inputs को validate करता है।

    Returns:
        (True,  "")            → inputs valid हैं
        (False, "error msg")   → कोई problem है
    """
    if not api_key or not api_key.strip():
        return False, "🔑 **API Key खाली है!** Sidebar में OpenRouter API Key डालें।"
    if not api_key.startswith("sk-"):
        return False, "🔑 **Invalid API Key format!** OpenRouter keys 'sk-' से शुरू होती हैं।"
    if not topic or not topic.strip():
        return False, "✏️ **Topic खाली है!** कृपया कोई topic डालें।"
    if len(topic.strip()) < 3:
        return False, "✏️ **Topic बहुत छोटा है!** कम से कम 3 characters का topic डालें।"
    return True, ""


# ═══════════════════════════════════════════════════════════════
# FEATURE 2 — CONTENT HISTORY HELPERS
# ═══════════════════════════════════════════════════════════════

def add_to_history(topic: str, content_type: str, tone: str, language: str, content: str):
    """
    नया generated content को session history list में add करता है।

    हर entry एक dictionary है जिसमें:
        id           : unique number (1, 2, 3...)
        timestamp    : "03:45 PM" format
        date         : "15 Jun" format
        topic        : यूजर का topic
        content_type : Blog / Tweet / etc.
        tone         : Funny / Serious / Professional
        language     : Hindi / English / Hinglish
        content      : AI का full output

    Newest entries list की शुरुआत में होती हैं (insert at index 0)।
    """
    entry = {
        "id":           len(st.session_state.history) + 1,
        "timestamp":    datetime.datetime.now().strftime("%I:%M %p"),
        "date":         datetime.datetime.now().strftime("%d %b"),
        "topic":        topic.strip(),
        "content_type": content_type,
        "tone":         tone,
        "language":     language,
        "content":      content,
    }
    st.session_state.history.insert(0, entry)  # newest first


def make_download_filename(topic: str, content_type: str) -> str:
    """
    Download के लिए safe filename बनाता है।
    Special characters और spaces को clean करता है।

    Example: "AI का भविष्य" + "📝 Blog Post" → "AI__Post.txt"
    """
    clean = "".join(c if c.isalnum() or c == ' ' else '' for c in topic[:20])
    clean = clean.strip().replace(' ', '_') or "content"
    type_word = content_type.split()[-1] if content_type else "output"
    return f"{clean}_{type_word}.txt"


# ═══════════════════════════════════════════════════════════════
# SESSION STATE INITIALIZE
# ═══════════════════════════════════════════════════════════════

def init_session_state():
    """
    सभी session state variables को initialize करता है।

    Streamlit में session_state = data जो page refresh होने तक याद रहता है।
    अगर variable already exist करता है तो उसे touch नहीं करते
    (इसीलिए 'if key not in' check है)।

    Variables:
        generated_content   : Latest AI output
        last_topic          : Latest topic
        generation_count    : Total generations this session
        history             : List of all past outputs  ← NEW
        viewing_history_id  : History item currently being viewed  ← NEW
    """
    defaults = {
        "generated_content":  "",
        "last_topic":         "",
        "generation_count":   0,
        "history":            [],
        "viewing_history_id": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session_state()


# ═══════════════════════════════════════════════════════════════
# AUTO-LOGIN — env से key एक बार load करो
# ═══════════════════════════════════════════════════════════════

env_api_key = load_api_key_from_env()


# ═══════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("### ⚙️ Studio Settings")
    st.markdown("---")

    # ── API Key (Auto or Manual) ──
    st.markdown("**🔑 OpenRouter API Key**")

    if env_api_key:
        # ✅ Auto-login success
        st.markdown(
            '<div class="success-box">✅ <strong>Auto-Login!</strong><br>API Key Secrets से load हुई।</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            f'<div style="font-family:Space Mono,monospace;font-size:0.68rem;'
            f'color:rgba(200,200,230,0.38);">Key: {env_api_key[:8]}••••••••</div>',
            unsafe_allow_html=True
        )
        with st.expander("🔄 अलग Key use करनी है?"):
            manual_key = st.text_input(
                "Override Key",
                type="password",
                placeholder="sk-or-v1-...",
                label_visibility="collapsed"
            )
        api_key = manual_key.strip() if manual_key and manual_key.strip() else env_api_key
    else:
        # Manual entry
        api_key = st.text_input(
            "API Key",
            type="password",
            placeholder="sk-or-v1-...",
            help="API Key यहाँ से लें: https://openrouter.ai/keys",
            label_visibility="collapsed"
        )
        if api_key:
            if api_key.startswith("sk-"):
                st.markdown('<div class="success-box">✅ API Key format सही है।</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="error-box">⚠️ Key "sk-" से शुरू होनी चाहिए।</div>', unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="info-box">💡 <a href="https://openrouter.ai/keys" target="_blank" '
                'style="color:#93c5fd;">यहाँ से</a> free API Key लो।</div>',
                unsafe_allow_html=True
            )

    st.markdown("---")

    st.markdown("**🎨 Content Type**")
    content_type = st.selectbox(
        "Content Type",
        ["📝 Blog Post", "🐦 Tweet Thread", "📢 Ad Copy",
         "📧 Email Newsletter", "🎬 YouTube Script", "💡 Instagram Caption"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("**🎭 Tone / Style**")
    tone = st.radio("Tone", ["😄 Funny", "🎯 Serious", "💼 Professional"], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("**🌐 Output Language**")
    language = st.radio("Language", ["🇮🇳 Hindi", "🇺🇸 English", "🤝 Hinglish"], label_visibility="collapsed")

    st.markdown("---")
    if st.session_state.generation_count > 0:
        st.markdown(
            f'<div class="info-box">📊 इस session में '
            f'<strong>{st.session_state.generation_count}</strong> content generate हुए।</div>',
            unsafe_allow_html=True
        )
    st.markdown(
        f'<div style="font-family:Space Mono,monospace;font-size:0.62rem;'
        f'color:rgba(200,200,230,0.28);margin-top:0.8rem;">'
        f'Model: {MODEL_NAME}<br>v2.0 · OpenRouter</div>',
        unsafe_allow_html=True
    )


# ═══════════════════════════════════════════════════════════════
# MAIN PAGE
# ═══════════════════════════════════════════════════════════════

st.markdown("""
<div class="hero-banner">
    <p class="hero-title">✨ All-in-One AI Content Studio</p>
    <p class="hero-subtitle">// v2.0 · Gemini 2.0 Flash · History + Smart Actions + Auto-Login</p>
</div>
""", unsafe_allow_html=True)

# ── TABS ──
tab_studio, tab_history = st.tabs([
    "🎨  Studio",
    f"🕒  History  ({len(st.session_state.history)})"
])


# ╔═══════════════════════════════════╗
# ║       TAB 1 — STUDIO             ║
# ╚═══════════════════════════════════╝

with tab_studio:
    col_left, col_right = st.columns([1, 1], gap="large")

    # ── Input Column ──
    with col_left:
        st.markdown("#### 📌 Topic & Instructions")

        topic = st.text_area(
            "Topic",
            placeholder="जैसे: 'AI का भविष्य', 'IPL 2025 की best moments', 'Productivity tips for students'...",
            height=125,
            label_visibility="collapsed"
        )

        extra_instructions = st.text_area(
            "Extra Instructions (optional)",
            placeholder="जैसे: 'Gen-Z audience के लिए', 'थोड़ा sarcastic रखो', '3 hashtags ज़रूर दो'...",
            height=75,
            label_visibility="collapsed"
        )

        st.markdown(
            f'<div style="margin:0.4rem 0;">'
            f'<span class="tag-pill tag-type">{content_type}</span>'
            f'<span class="tag-pill tag-tone">{tone}</span>'
            f'<span class="tag-pill tag-lang">{language}</span>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown("<br>", unsafe_allow_html=True)
        generate_clicked = st.button("🚀 Generate Content", use_container_width=True, type="primary")

    # ── Output Column ──
    with col_right:
        st.markdown("#### 📤 Generated Output")

        # ── Generation Logic ──
        if generate_clicked:
            is_valid, err_msg = validate_inputs(api_key, topic)
            if not is_valid:
                st.markdown(f'<div class="error-box">{err_msg}</div>', unsafe_allow_html=True)
            else:
                prompt = build_prompt(content_type, topic, tone, language, extra_instructions)
                with st.spinner("🤖 AI सोच रहा है... थोड़ा wait करें..."):
                    success, result = call_openrouter_api(api_key, prompt)

                if success:
                    st.session_state.generated_content  = result
                    st.session_state.last_topic         = topic.strip()
                    st.session_state.generation_count  += 1
                    st.session_state.viewing_history_id = None

                    # FEATURE 2 — History में save करो
                    add_to_history(topic, content_type, tone, language, result)
                    st.markdown('<div class="success-box">✅ Content तैयार है!</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="error-box">{result}</div>', unsafe_allow_html=True)
                    st.session_state.generated_content = ""

        # ── What to display: history item या latest? ──
        display_content  = ""
        display_topic    = ""
        display_type     = content_type
        display_tone     = tone
        display_language = language

        if st.session_state.viewing_history_id is not None:
            # History से कोई specific item देख रहे हैं
            for item in st.session_state.history:
                if item["id"] == st.session_state.viewing_history_id:
                    display_content  = item["content"]
                    display_topic    = item["topic"]
                    display_type     = item["content_type"]
                    display_tone     = item["tone"]
                    display_language = item["language"]
                    break
            st.markdown(
                f'<div class="info-box">📂 History item देख रहे हैं: <strong>{display_topic[:40]}</strong></div>',
                unsafe_allow_html=True
            )
        elif st.session_state.generated_content:
            display_content = st.session_state.generated_content
            display_topic   = st.session_state.last_topic

        # ── Output Card ──
        if display_content:
            short_topic = display_topic[:36] + ("..." if len(display_topic) > 36 else "")
            st.markdown(
                f'<div class="output-card">'
                f'<div class="output-label">// output · {short_topic}</div>'
                f'<div style="line-height:1.8;font-size:0.92rem;">{display_content}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

            # ────────────────────────────────────────────────────
            # FEATURE 3 — SMART ACTIONS
            # ────────────────────────────────────────────────────
            #
            # तीन actions:
            #   ⬇️ Download .txt  — browser को file download कराता है
            #   📋 Copy           — expandable text area + keyboard shortcut
            #   🗑️ Clear          — output clear करके empty state पर जाता है

            st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
            act1, act2, act3 = st.columns([1.1, 1.2, 0.8])

            with act1:
                # st.download_button:
                #   data      = bytes (file content)
                #   file_name = browser में जो नाम save होगा
                #   mime      = MIME type (text/plain = .txt)
                fname = make_download_filename(display_topic, display_type)
                file_text = (
                    f"AI Content Studio v2.0 — Output\n"
                    f"{'='*44}\n"
                    f"Topic    : {display_topic}\n"
                    f"Type     : {display_type}\n"
                    f"Tone     : {display_tone}\n"
                    f"Language : {display_language}\n"
                    f"{'='*44}\n\n"
                    f"{display_content}"
                )
                st.download_button(
                    label="⬇️ Download .txt",
                    data=file_text.encode("utf-8"),
                    file_name=fname,
                    mime="text/plain",
                    use_container_width=True,
                    help=f"'{fname}' के रूप में save होगा"
                )

            with act2:
                # Copy: Streamlit में direct clipboard API नहीं है।
                # Solution: Expandable text area — यूजर Ctrl+A → Ctrl+C कर सकता है।
                with st.expander("📋 Copy Text"):
                    st.text_area(
                        "copy_box",
                        value=display_content,
                        height=190,
                        label_visibility="collapsed"
                    )
                    st.markdown(
                        '<div style="font-family:Space Mono,monospace;font-size:0.62rem;'
                        'color:rgba(200,200,230,0.38);text-align:center;margin-top:0.2rem;">'
                        'Ctrl+A → Ctrl+C to copy all</div>',
                        unsafe_allow_html=True
                    )

            with act3:
                if st.button("🗑️ Clear", use_container_width=True, help="Output clear करो"):
                    st.session_state.generated_content  = ""
                    st.session_state.viewing_history_id = None
                    st.rerun()

        else:
            # Empty state
            st.markdown("""
            <div style="
                border: 2px dashed rgba(147,51,234,0.16);
                border-radius: 14px;
                padding: 2.8rem 1.5rem;
                text-align: center;
                color: rgba(200,200,230,0.3);
            ">
                <div style="font-size:2.8rem;margin-bottom:0.7rem;">🎨</div>
                <div style="font-family:'Space Mono',monospace;font-size:0.8rem;line-height:1.75;">
                    Topic डालो, settings चुनो,<br>और 🚀 Generate दबाओ!
                </div>
            </div>
            """, unsafe_allow_html=True)


# ╔═══════════════════════════════════╗
# ║       TAB 2 — HISTORY            ║
# ╚═══════════════════════════════════╝

with tab_history:
    """
    FEATURE 2 — CONTENT HISTORY
    ════════════════════════════
    Session के दौरान सभी generated outputs यहाँ दिखते हैं।
    List newest-first order में है।
    हर item पर "Studio में देखो" button है — click करने पर
    वह content Studio tab में दिखने लगता है।
    हर item का अलग Download button भी है।
    Session end होने पर history automatically clear होती है।
    """

    if not st.session_state.history:
        st.markdown("""
        <div style="
            border: 2px dashed rgba(147,51,234,0.14);
            border-radius: 14px;
            padding: 3rem 2rem;
            text-align: center;
            color: rgba(200,200,230,0.28);
            margin-top: 1rem;
        ">
            <div style="font-size:2.5rem;margin-bottom:0.6rem;">🕒</div>
            <div style="font-family:'Space Mono',monospace;font-size:0.8rem;line-height:1.8;">
                अभी कोई history नहीं।<br>Studio में content generate करो!
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown(
            f'<div class="info-box">📚 <strong>{len(st.session_state.history)}</strong> items इस session में generate हुए।</div>',
            unsafe_allow_html=True
        )

        for item in st.session_state.history:
            is_active   = (st.session_state.viewing_history_id == item["id"])
            card_border = "rgba(124,58,237,0.55)" if is_active else "rgba(147,51,234,0.16)"
            card_bg     = "rgba(124,58,237,0.09)"  if is_active else "rgba(255,255,255,0.022)"
            preview     = item["content"][:110].replace("\n", " ") + "..."

            # History card HTML
            st.markdown(f"""
            <div style="
                background:{card_bg};
                border:1px solid {card_border};
                border-radius:12px;
                padding:1rem 1.2rem;
                margin-bottom:0.5rem;
                transition:all 0.2s;
            ">
                <div style="font-family:'Space Mono',monospace;font-size:0.62rem;
                            color:rgba(200,200,230,0.38);margin-bottom:0.2rem;">
                    #{item['id']} · {item['date']} {item['timestamp']}
                </div>
                <div style="font-weight:700;font-size:0.9rem;color:#e8e8f0;
                            margin-bottom:0.3rem;overflow:hidden;
                            white-space:nowrap;text-overflow:ellipsis;">
                    {item['topic']}
                </div>
                <div style="margin-bottom:0.45rem;">
                    <span class="tag-pill tag-type" style="font-size:0.6rem;padding:0.1rem 0.45rem;">{item['content_type']}</span>
                    <span class="tag-pill tag-tone" style="font-size:0.6rem;padding:0.1rem 0.45rem;">{item['tone']}</span>
                    <span class="tag-pill tag-lang" style="font-size:0.6rem;padding:0.1rem 0.45rem;">{item['language']}</span>
                </div>
                <div style="font-size:0.76rem;color:rgba(200,200,230,0.44);line-height:1.5;">
                    {preview}
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Buttons row for each history item
            hcol1, hcol2 = st.columns([1, 1])

            with hcol1:
                # View in Studio button
                btn_text = "✅ देख रहे हैं" if is_active else "👁️ Studio में देखो"
                if st.button(btn_text, key=f"view_{item['id']}", use_container_width=True):
                    st.session_state.viewing_history_id = item["id"]
                    st.rerun()

            with hcol2:
                # Per-item download button
                dl_name = make_download_filename(item["topic"], item["content_type"])
                dl_body = (
                    f"AI Content Studio v2 — History #{item['id']}\n"
                    f"{'='*44}\n"
                    f"Date     : {item['date']} {item['timestamp']}\n"
                    f"Topic    : {item['topic']}\n"
                    f"Type     : {item['content_type']}\n"
                    f"Tone     : {item['tone']}\n"
                    f"Language : {item['language']}\n"
                    f"{'='*44}\n\n"
                    f"{item['content']}"
                )
                st.download_button(
                    label="⬇️ Download",
                    data=dl_body.encode("utf-8"),
                    file_name=dl_name,
                    mime="text/plain",
                    key=f"dl_{item['id']}",
                    use_container_width=True
                )

        st.markdown("---")
        if st.button("🗑️ सारी History Clear करो", use_container_width=True):
            st.session_state.history             = []
            st.session_state.viewing_history_id  = None
            st.session_state.generated_content   = ""
            st.rerun()


# ═══════════════════════════════════════════════════════════════
# HOW TO USE
# ═══════════════════════════════════════════════════════════════

st.markdown("---")
with st.expander("ℹ️ कैसे use करें? — Complete Guide"):
    st.markdown("""
    **Studio Use:**  
    1. [OpenRouter](https://openrouter.ai/keys) से free API Key लो।  
    2. Sidebar में Key paste करो **या** Replit Secrets में set करो (auto-login)।  
    3. Content Type, Tone, Language चुनो।  
    4. Topic लिखो → **🚀 Generate** दबाओ।  
    5. **⬇️ Download .txt** या **📋 Copy** करो।  
    6. **🕒 History tab** में past outputs देखो।  

    ---
    **🔐 Replit Auto-Login Setup:**
    ```
    Replit → बाईं sidebar → 🔒 Secrets
    Key   : OPENROUTER_API_KEY
    Value : sk-or-v1-yourkey...
    → "Add new secret" → App restart
    → Auto-login ✅ दिखेगा!
    ```

    **💡 Pro Tips:**
    - Specific topic → Better content
    - Tweet Thread + Funny + Hinglish = viral content
    - History tab से पुराने outputs compare करो
    - Download करके अपना content library बनाओ!
    """)

st.markdown(
    '<div class="footer">Built with ❤️ using Python · Streamlit · OpenRouter · Gemini 2.0 Flash</div>',
    unsafe_allow_html=True
)
