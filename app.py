import streamlit as st
import fitz
import pandas as pd
import re
from sentence_transformers import SentenceTransformer, util
import io
import random

st.set_page_config(page_title="TalentAI: Sovereign", layout="wide")

# UI STYLING
st.markdown("""
<style>
    .stApp { background: #0b0e14; color: #c9d1d9; }
    .card { background: #1c2128; padding: 25px; border-radius: 12px; border-left: 10px solid #58a6ff; margin-bottom: 20px; }
    .coach-card { background: #0d1117; padding: 25px; border-radius: 15px; border: 2px solid #4ade80; margin-bottom: 30px; }
    .soul-header { color: #a371f7; font-weight: bold; text-transform: uppercase; font-size: 12px; border-bottom: 1px solid #333; margin-bottom: 8px; display: block;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_model():
    return SentenceTransformer('all-MiniLM-L6-v2')

model = load_model()

def get_intel(name, matched, jd_keys):
    random.seed(name)
    primary = matched[0] if matched else "Strategic Resilience"
    missing = list(set(jd_keys) - set(matched))
    return {
        "why": f"Elite mastery in {primary} enables immediate tactical leadership.",
        "question": f"Regarding {primary}: When has your intuition overruled standard data?",
        "learn": f"Master the framework of {missing[0] if missing else 'Systems Design'}.",
        "courses": [f"Advanced {primary} (Coursera)", f"Strategic {missing[0] if missing else 'Leadership'} (Udemy)"]
    }

def process_audit(files, jd_text):
    jd_emb = model.encode(jd_text, convert_to_tensor=True)
    jd_keys = set(re.findall(r'[A-Z][a-z]+|[A-Z]{2,}', jd_text))
    results = []
    for f in files:
        try:
            with fitz.open(stream=io.BytesIO(f.read()), filetype="pdf") as doc:
                txt = " ".join([p.get_text() for p in doc])
            score = float(util.cos_sim(model.encode(txt, convert_to_tensor=True), jd_emb).item() * 100)
            ats_keys = set(re.findall(r'[A-Z][a-z]+|[A-Z]{2,}', txt))
            matched = list(jd_keys.intersection(ats_keys))
            results.append({
                "Name": f.name, 
                "Score": round(score, 1), 
                "ATS": round((len(matched)/len(jd_keys)*100),1) if jd_keys else 0, 
                "Lacks": list(jd_keys - ats_keys), 
                "Intel": get_intel(f.name, matched, jd_keys)
            })
        except Exception as e:
            continue
    return sorted(results, key=lambda x: x['Score'], reverse=True)

# Safety check for persistent data
if 'master_data' not in st.session_state:
    st.session_state.master_data = []
if 'role' not in st.session_state:
    st.session_state.role = None

if st.session_state.role is None:
    st.markdown("<h1 style='text-align:center;'>🧿 TalentAI Hub</h1>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    if c1.button("👔 HR PORTAL", use_container_width=True):
        st.session_state.role = "HR"
        st.rerun()
    if c2.button("🧠 COACH PORTAL", use_container_width=True):
        st.session_state.role = "COACH"
        st.rerun()
else:
    if st.sidebar.button("⬅️ Switch Mode"):
        st.session_state.role = None
        st.rerun()

if st.session_state.role == "HR":
    st.title("👔 HR Selection")
    files = st.file_uploader("Upload Resumes", accept_multiple_files=True)
    jd = st.text_area("Requirements")
    slots = st.number_input("Core Slots", min_value=1, value=1)
    if st.button("🚀 AUDIT") and files and jd:
        st.session_state.master_data = process_audit(files, jd)
    
    if st.session_state.master_data:
        for row in st.session_state.master_data[:slots]:
            st.markdown(f'<div class="card"><h3>{row["Name"]} ({row["Score"]}%)</h3><p><b>Why:</b> {row["Intel"]["why"]}</p></div>', unsafe_allow_html=True)

elif st.session_state.role == "COACH":
    st.title("🧠 Growth Center")
    files = st.file_uploader("Upload Resumes", accept_multiple_files=True)
    jd = st.text_area("Target Vision")
    if st.button("🚀 ANALYZE") and files and jd:
        st.session_state.master_data = process_audit(files, jd)
    
    if st.session_state.master_data:
        st.subheader("🏆 Elite Leaderboard")
        for i, c in enumerate(st.session_state.master_data[:10]):
            medal = "🥇" if i==0 else "🥈" if i==1 else "🥉" if i==2 else "🎖️"
            st.write(f"{medal} Rank {i+1}: {c['Name']} - Match: {c['Score']}%")
