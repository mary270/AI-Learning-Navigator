import streamlit as st
import requests
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import pandas as pd
import json
import re
import os
import textwrap
from typing import Dict, List, Optional
from dotenv import load_dotenv

# --- CONFIGURATION ---
load_dotenv()
st.set_page_config(page_title="AI Learning Navigator", layout="wide", initial_sidebar_state="expanded")

# --- COMPONENT: AI ENGINE (PORTED FROM BACKEND) ---
def get_ai_response(prompt: str, api_key: str):
    models_to_try = ["gemini-1.5-flash", "gemini-1.5-flash-latest", "gemini-1.5-pro", "gemini-pro"]
    for model_name in models_to_try:
        try:
            for api_version in ["v1beta", "v1"]:
                url = f"https://generativelanguage.googleapis.com/{api_version}/models/{model_name}:generateContent?key={api_key}"
                headers = {'Content-Type': 'application/json'}
                payload = {"contents": [{"parts": [{"text": prompt}]}]}
                response = requests.post(url, headers=headers, json=payload, timeout=12)
                if response.status_code == 200:
                    text = response.json()['candidates'][0]['content']['parts'][0]['text']
                    json_match = re.search(r'\{.*\}', text, re.DOTALL) or re.search(r'\[.*\]', text, re.DOTALL)
                    if json_match:
                        return json.loads(json_match.group())
                    return json.loads(text.strip())
        except:
            continue
    return {"error": "AI Error: Could not generate content. Please check your API key."}

# --- FALLBACK DATA ---
LOCAL_FALLBACKS = {
    "WEB DEVELOPMENT": {
        "knowledge_graph": {
            "HTML & Semantic Tagging": [],
            "CSS Fundamentals & Flexbox": ["HTML & Semantic Tagging"],
            "JavaScript Basics": ["CSS Fundamentals & Flexbox"],
            "DOM Manipulation": ["JavaScript Basics"],
            "React.js or Vue.js": ["DOM Manipulation"],
            "API Integration & Fetch": ["JavaScript Basics"]
        },
        "resources": {
            "HTML & Semantic Tagging": "https://developer.mozilla.org/en-US/docs/Learn/HTML",
            "CSS Fundamentals & Flexbox": "https://css-tricks.com/snippets/css/a-guide-to-flexbox/",
            "JavaScript Basics": "https://javascript.info/",
            "DOM Manipulation": "https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model",
            "React.js or Vue.js": "https://react.dev/learn",
            "API Integration & Fetch": "https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch"
        }
    }
}

# --- UNIFIED UI THEME ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, .stApp { font-family: 'Inter', sans-serif; background-color: #ffffff; color: #1a202c; }
    .stAlert div { color: #1a202c !important; }
    .stAlert p { color: #1a202c !important; font-weight: 500 !important; }
    .stApp { background-color: #fdfdfd; }
    h1, h2, h3 { color: #1a202c !important; font-weight: 800 !important; margin-bottom: 12px !important; }
    .stSidebar { background-color: #ffffff !important; border-right: 1px solid #e2e8f0; }
    .instruction-label { font-weight: 700; color: #14bf96; margin-top: 15px; display: block; text-transform: uppercase; font-size: 0.8rem; letter-spacing: 0.05em; }
    .stButton>button { width: 100%; border-radius: 8px; height: 3em; background-color: #14bf96; color: #ffffff; border: none; font-weight: 600; font-size: 1rem; transition: all 0.2s ease; }
    .stButton>button:hover { background-color: #11a683; color: #ffffff; box-shadow: 0 4px 12px rgba(20, 191, 150, 0.2); }
    .reading-card { background-color: #ffffff; padding: 24px; border-radius: 12px; border: 1px solid #e2e8f0; margin-bottom: 16px; color: #1a202c; box-shadow: 0 2px 4px rgba(0,0,0,0.02); }
    .stProgress > div > div > div > div { background-color: #14bf96; }
    [data-testid="stMetricValue"] { color: #1a202c !important; font-weight: 700 !important; }
    [data-testid="stMetricLabel"] { color: #4a5568 !important; font-weight: 500 !important; }
    </style>
    """, unsafe_allow_html=True)

# --- INITIALIZE STATE ---
if "domain" not in st.session_state:
    st.session_state.domain = ""
    st.session_state.kg_data = {}
    st.session_state.resources = {}
    st.session_state.mastery = {}

# --- APP HEADER ---
st.title("Instructional Learning Navigator")
st.write("**A clean, easy-to-use tool for students and teachers to generate custom study plans.**")
st.markdown("---")

# --- SIDEBAR ---
st.sidebar.markdown("### 🛠️ Configuration Panel")
st.sidebar.markdown('<p class="instruction-label">STEP 1: INSERT GEMINI API KEY HERE</p>', unsafe_allow_html=True)
api_key = st.sidebar.text_input("Gemini API Key", type="password", key="api_key_input")

st.sidebar.markdown('<p class="instruction-label">STEP 2: ENTER YOUR STUDY TOPIC</p>', unsafe_allow_html=True)
domain_input = st.sidebar.text_input("Domain Name", placeholder="e.g. Physics, Coding, Math")

if st.sidebar.button("🚀 CREATE MY LEARNING PLAN"):
    if not api_key: st.sidebar.error("Error: Missing Gemini API Key")
    elif not domain_input: st.sidebar.error("Error: Missing Topic")
    else:
        with st.spinner("AI is organizing your roadmap..."):
            prompt = f"Create a professional learning roadmap JSON for '{domain_input}' with 6-8 topics, prerequisites, and DIRECT resource URLs (no google search links)."
            ai_data = get_ai_response(prompt, api_key)
            if "error" not in ai_data:
                st.session_state.domain = domain_input
                st.session_state.kg_data = ai_data["knowledge_graph"]
                st.session_state.resources = ai_data["resources"]
                st.session_state.mastery = {t: 0.0 for t in ai_data["knowledge_graph"]}
                st.rerun()
            else:
                st.sidebar.error(ai_data["error"])

st.sidebar.markdown("---")
st.sidebar.markdown("### 📈 My Score & Progress")

if st.session_state.kg_data:
    total_topics = len(st.session_state.kg_data)
    completed_topics = sum(1 for v in st.session_state.mastery.values() if v >= 0.8)
    completion_rate = (completed_topics / total_topics * 100) if total_topics > 0 else 0
    avg_mastery = (sum(st.session_state.mastery.values()) / total_topics * 100) if total_topics > 0 else 0
    
    c1, c2 = st.sidebar.columns(2)
    with c1: st.metric("Mastery Score", f"{int(avg_mastery)}%")
    with c2: st.metric("Course Progress", f"{int(completion_rate)}%")
    st.sidebar.progress(avg_mastery / 100)
    
    weak_topics = [t for t, s in st.session_state.mastery.items() if s < 0.6]
    if weak_topics:
        with st.sidebar.expander("Recommended Review"):
            for t in weak_topics: st.write(f"- {t}")

# --- DASHBOARD ---
if not st.session_state.kg_data:
    st.info("👋 Welcome! Use the sidebar to create your first learning roadmap.")
else:
    col_vis, col_plan = st.columns([1.2, 1])
    
    with col_vis:
        st.subheader("🏁 Your Step-by-Step Learning Path")
        G = nx.DiGraph()
        for t, p_list in st.session_state.kg_data.items():
            G.add_node(t)
            for p in p_list: G.add_edge(p, t)
        
        try:
            linear_steps = list(nx.topological_sort(G))
            pos = {node: (0, -i) for i, node in enumerate(linear_steps)}
        except:
            linear_steps = list(G.nodes())
            pos = {node: (0, -i) for i, node in enumerate(linear_steps)}

        fig, ax = plt.subplots(figsize=(8, 8))
        fig.patch.set_facecolor('#ffffff')
        nx.draw_networkx_edges(G, pos, edge_color="#718096", width=2, arrows=True, arrowsize=20, arrowstyle='-|>', ax=ax)
        
        for i, node in enumerate(linear_steps):
            is_mastered = st.session_state.mastery.get(node, 0) >= 0.8
            color = "#14bf96" if is_mastered else "#ffffff"
            nx.draw_networkx_nodes(G, pos, nodelist=[node], node_color=color, node_size=3500, edgecolors="#14bf96", linewidths=2, ax=ax)
            wrapped_text = f"S{i+1}: " + textwrap.fill(node, width=12)
            ax.text(0, -i, wrapped_text, fontsize=8, weight="bold", color="#ffffff" if is_mastered else "#1a202c", ha='center', va='center')
        
        ax.set_axis_off()
        plt.margins(0.3, 0.1)
        st.pyplot(fig)
        st.write("**Legend:** 🟢 Green = Done | ⚪ White = Next")

    with col_plan:
        st.subheader("📖 Study Plan")
        for topic in linear_steps:
            if st.session_state.mastery.get(topic, 0) < 0.8:
                st.markdown(f"""<div class="reading-card"><h3 style="margin-top:0;">{topic}</h3></div>""", unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1: st.link_button("🌐 Open Resource", st.session_state.resources.get(topic, "#"), use_container_width=True)
                with c2: 
                    if st.button("Mark as Complete", key=f"comp_{topic}"):
                        st.session_state.mastery[topic] = 1.0
                        st.balloons()
                        st.rerun()
                st.markdown("<br>", unsafe_allow_html=True)
        
    st.markdown("---")
    st.subheader("✅ Skills Validation")
    sel_topic = st.selectbox("Topic to test:", linear_steps)
    if st.button("🏁 START QUIZ"):
        with st.spinner("Generating Quiz..."):
            prompt = f"Generate 5 expert MCQs for '{sel_topic}' in JSON format. Fields: question, options, correct_index, explanation."
            quiz_data = get_ai_response(prompt, api_key)
            if isinstance(quiz_data, list):
                st.session_state.quiz_list = quiz_data
                st.session_state.quiz_idx = 0
                st.session_state.quiz_score = 0
                st.session_state.quiz_topic = sel_topic
                st.session_state.answered = False

    if "quiz_list" in st.session_state and st.session_state.quiz_topic == sel_topic:
        q = st.session_state.quiz_list[st.session_state.quiz_idx]
        st.warning(f"Question {st.session_state.quiz_idx+1}/5")
        st.markdown(f"#### {q['question']}")
        choice = st.radio("Answer:", q["options"], key=f"q_{st.session_state.quiz_idx}")
        if st.button("SUBMIT") and not st.session_state.answered:
            st.session_state.answered = True
            if q["options"].index(choice) == q["correct_index"]:
                st.success("Correct!")
                st.session_state.quiz_score += 1
                st.session_state.mastery[sel_topic] = min(1.0, st.session_state.mastery[sel_topic] + 0.2)
            else:
                st.error(f"Wrong! Answer was: {q['options'][q['correct_index']]}")
            st.info(f"**Explanation:** {q.get('explanation','')}")
        
        if st.session_state.answered:
            if st.button("NEXT"):
                if st.session_state.quiz_idx < 4:
                    st.session_state.quiz_idx += 1
                    st.session_state.answered = False
                    st.rerun()
                else:
                    st.balloons()
                    st.success(f"Finished! Score: {st.session_state.quiz_score}/5")
                    del st.session_state.quiz_list
                    st.rerun()
