
import streamlit as st
import requests
import json

# 1. Page Configuration (Browser Tab details)
st.set_page_config(
    page_title="AI Creative Studio",
    page_icon="✨",
    layout="centered"
)

# 2. Advanced Professional Styling (CSS)
st.markdown("""
    <style>
    .main {
        background-color: #F8F9FA;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        background-color: #007BFF;
        color: white;
        font-weight: bold;
        border: none;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #0056b3;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    .stTextArea textarea {
        border-radius: 10px;
        border: 1px solid #E0E0E0;
    }
    .reportview-container .main .block-container {
        padding-top: 2rem;
    }
    .status-box {
        padding: 10px;
        border-radius: 8px;
        background-color: #E3F2FD;
        color: #0D47A1;
        font-size: 0.9rem;
        text-align: center;
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# 3. Backend Logic (Hidden from UI)
def generate_ai_content(prompt):
    # API Key from Streamlit Secrets
    api_key = st.secrets.get("OPENROUTER_API_KEY")
    
    if not api_key:
        st.error("System Error: API Configuration missing in Backend.")
        return None

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "google/gemini-2.0-flash-lite-preview-02-05:free", # Using the latest free flash model
        "messages": [
            {"role": "system", "content": "You are a professional content creator. Write high-quality, engaging content based on the user's topic."},
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(url, headers=headers, data=json.dumps(data))
        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content']
        else:
            return f"Backend Error: {response.status_code}"
    except Exception as e:
        return f"Connection Error: {str(e)}"

# 4. Professional User Interface
st.title("✨ AI Creative Content Studio")
st.markdown("##### Transform your ideas into professional content instantly.")
st.markdown('<div class="status-box">System Status: Connected & Ready 🚀</div>', unsafe_allow_html=True)

# Input Section
with st.container():
    topic = st.text_area("What would you like me to write about today?", placeholder="Enter your topic or keywords here...", height=150)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_btn = st.button("Generate Content")

# Output Section
if generate_btn:
    if topic.strip():
        with st.spinner("Writing your masterpiece..."):
            result = generate_ai_content(topic)
            if result:
                st.markdown("---")
                st.subheader("📝 Your Generated Content")
                st.markdown(result)
                st.button("Copy to Clipboard", on_click=lambda: st.write("Content Copied! (Simulated)"))
    else:
        st.warning("Please enter a topic first.")

# Footer
st.markdown("---")
st.caption("© 2026 Professional AI Studio | Powered by Gemini Flash")
   
