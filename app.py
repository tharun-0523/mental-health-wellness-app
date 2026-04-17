import streamlit as st
import pandas as pd
from datetime import datetime, date
import json
import os
from groq import Groq

# ====================== CONFIG ======================
st.set_page_config(
    page_title="Wellness Agent • tharun",
    page_icon="🧘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Groq Client
try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except KeyError:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

if "groq_key" not in st.session_state:
    st.session_state.groq_key = GROQ_API_KEY

# Load/Save Mood History
DATA_FILE = "mood_history.json"

def load_history():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_history(history):
    with open(DATA_FILE, "w") as f:
        json.dump(history, f, indent=2)


def get_memory_summary(history):
    if not history:
        return "No mood history yet. Stay curious and kind to yourself."

    recent = history[-5:]
    mood_values = [entry.get('mood', 0) for entry in recent]
    triggers = [t for entry in history for t in entry.get('triggers', [])]
    avg_mood = round(sum(mood_values) / len(mood_values), 1) if mood_values else 0
    summary = [
        f"Average mood over the latest entries: {avg_mood}/10.",
        f"Recent moods: {', '.join(str(m) for m in mood_values)}.",
    ]
    if triggers:
        summary.append(f"Common triggers I noticed: {', '.join(sorted(set(triggers))) }.")
    return ' '.join(summary)

# ====================== SIDEBAR ======================
st.sidebar.title("🧘 Wellness Agent")
st.sidebar.markdown(f"**Hi User** 👋")

groq_key = st.sidebar.text_input("Groq API Key", type="password", value=st.session_state.groq_key)
if groq_key:
    st.session_state.groq_key = groq_key

current_key = st.session_state.groq_key
if current_key:
    client = Groq(api_key=current_key)
else:
    client = None
    st.sidebar.warning("⚠️ Enter your Groq API key to enable AI features.")
page = st.sidebar.radio("Navigate", 
    ["Dashboard", "Mood Check-in", "History", "Mindfulness", "Wellness Plan"])

st.sidebar.markdown("---")
st.sidebar.caption("Powered by Groq AI • Llama 3")

# ====================== DATA ======================
history = load_history()

# ====================== DASHBOARD ======================
if page == "Dashboard":
    st.markdown(
        """
        <style>
        .dashboard-hero { padding: 28px 32px; border-radius: 30px; background: linear-gradient(135deg, #5544ff 0%, #6fc8ff 100%); color: white; margin-bottom: 0; }
        .dashboard-hero h1 { margin-bottom: 8px; }
        .dashboard-hero p { margin-top: 0; opacity: 0.92; }
        .chat-container-wrapper { border-radius: 32px; background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 0; overflow: hidden; box-shadow: 0 25px 50px rgba(5, 5, 5, 0.25), inset 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.08); margin-top: 0; }
        .chat-header { background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%); padding: 20px 28px; border-bottom: 1px solid rgba(255,255,255,0.1); margin: 0; }
        .chat-header h3 { margin: 0; color: white; font-size: 1.25rem; font-weight: 700; }
        .chat-card { border-radius: 0; padding: 24px 28px; background: transparent; border: none; min-height: 380px; overflow-y: auto; display: flex; flex-direction: column; gap: 12px; margin: 0; }
        .chat-message.user { background: linear-gradient(135deg, #0ea5e9 0%, #06b6d4 100%); color: white; border-radius: 22px 22px 4px 22px; padding: 14px 18px; margin: 6px 0; max-width: 85%; align-self: flex-end; font-weight: 500; box-shadow: 0 4px 12px rgba(6, 182, 212, 0.3); }
        .chat-message.assistant { background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%); color: white; border-radius: 22px 22px 22px 4px; padding: 14px 18px; margin: 6px 0; max-width: 85%; align-self: flex-start; font-weight: 500; box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3); }
        .chat-window { display: flex; flex-direction: column; gap: 8px; }
        .chat-input-wrapper { border-top: 1px solid rgba(255,255,255,0.1); padding: 20px 28px; background: rgba(15,23,42,0.6); }
        .chat-section { border-radius: 28px; background: #f8fafc; padding: 20px; box-shadow: 0 30px 60px rgba(15, 23, 42, 0.08); }
        .small-metric { border-radius: 18px; padding: 18px 20px; background: #ffffff; border: 1px solid rgba(15,23,42,0.08); box-shadow: 0 12px 24px rgba(15, 23, 42, 0.08); }
        .small-metric h3 { margin: 0; color: #0f172a; font-size: 1rem; letter-spacing: 0.02em; text-transform: uppercase; opacity: 0.82; }
        .small-metric span { display: block; margin-top: 10px; font-size: 1.6rem; font-weight: 800; color: #111827; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class='dashboard-hero'>
            <h1>Health & Wellness Agent 🌿</h1>
            <p>Your AI companion is here to listen, reflect, and support your wellness journey with warmth and clarity.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    avg_mood = round(pd.DataFrame(history)['mood'].mean(), 1) if history else 7.5
    streak = 4
    recent_triggers = ", ".join(sorted(set([t for entry in history for t in entry.get('triggers', [])]))) if history else "None yet"
    memory_summary = get_memory_summary(history)

    # ===== MAIN CHAT SECTION - FEATURED FIRST =====
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "assistant",
                "content": "Hi there! I remember your recent moods and triggers, and I'm here for a warm, supportive conversation. Ask me anything about how you're feeling today."
            }
        ]

    st.markdown("<div class='chat-container-wrapper'>", unsafe_allow_html=True)
    st.markdown("<div class='chat-header'><h3>💬 Chat with your wellness companion</h3></div>", unsafe_allow_html=True)
    
    chat_container = st.container()
    with chat_container:
        st.markdown("<div class='chat-card'>", unsafe_allow_html=True)
        for message in st.session_state.chat_history[-10:]:
            role_class = "assistant" if message['role'] == 'assistant' else "user"
            st.markdown(
                f"<div class='chat-window'><div class='chat-message {role_class}'>{message['content']}</div></div>",
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='chat-input-wrapper'>", unsafe_allow_html=True)
    with st.form(key="ai_chat_form", clear_on_submit=True):
        user_prompt = st.text_area("Your message", height=80, placeholder="Tell me what you're experiencing, or ask for a mindful tip...", label_visibility="collapsed")
        col1, col2 = st.columns([3, 1])
        with col1:
            submitted = st.form_submit_button("Send message", use_container_width=True)
        with col2:
            reset_btn = st.form_submit_button("Reset", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if submitted and user_prompt:
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})
        if not client:
            st.warning("⚠️ Enter your Groq API key in the sidebar to use AI features.")
        else:
            with st.spinner("Your companion is reflecting..."):
                system_prompt = (
                    "You are a compassionate wellness assistant guiding the user. "
                    "Use a warm, supportive tone and remember the user's recent mood history and triggers. "
                    f"Memory summary: {memory_summary}"
                )
                messages = [
                    {"role": "system", "content": system_prompt},
                    *[
                        {"role": m['role'], "content": m['content']} 
                        for m in st.session_state.chat_history[-8:]
                    ]
                ]
                try:
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=messages,
                        temperature=0.72,
                        max_tokens=180,
                    )
                    assistant_text = response.choices[0].message.content
                except Exception:
                    assistant_text = "I'm here with you. Take a moment to breathe, and when you're ready, tell me more. 💙"
                st.session_state.chat_history.append({"role": "assistant", "content": assistant_text})
                st.rerun()

        if reset_btn:
            st.session_state.chat_history = [
                {
                    "role": "assistant",
                    "content": "Let's start fresh. How are you feeling today?"
                }
            ]
            st.rerun()

    # ===== SECONDARY METRICS SECTION =====
    st.markdown("<div style='margin-top: 32px;'></div>", unsafe_allow_html=True)
    st.markdown("### Your Wellness Insights")
    
    left, center, right = st.columns(3, gap="large")

    with left:
        st.markdown(f"<div class='small-metric'><h3>Average Mood</h3><span>{avg_mood}/10</span></div>", unsafe_allow_html=True)

    with center:
        st.markdown(f"<div class='small-metric'><h3>Current streak</h3><span>{streak} days</span></div>", unsafe_allow_html=True)

    with right:
        st.markdown(f"<div class='small-metric'><h3>Recent triggers</h3><span style='font-size: 0.95rem;'>{recent_triggers}</span></div>", unsafe_allow_html=True)

    # Mood trend chart
    if history:
        st.markdown("### Recent Mood Trend")
        df = pd.DataFrame(history[-7:])
        df['date'] = pd.to_datetime(df['date']).dt.date
        st.line_chart(df.set_index('date')['mood'], use_container_width=True, height=280)

# ====================== MOOD CHECK-IN ======================
elif page == "Mood Check-in":
    st.title("How are you feeling today?")
    
    mood = st.slider("Mood Score", 1, 10, 6, help="1 = Very Low, 10 = Excellent")
    
    emoji_map = {1:"😢", 2:"😟", 3:"🙁", 4:"😐", 5:"🙂", 6:"😊", 7:"😄", 8:"😃", 9:"🥰", 10:"🎉"}
    st.markdown(f"<h1 style='text-align:center; font-size:80px'>{emoji_map.get(mood, '😐')}</h1>", unsafe_allow_html=True)
    
    notes = st.text_area("Notes / What's on your mind?", placeholder="Work stress... slept well... etc.")
    triggers = st.text_input("Triggers (comma separated)", placeholder="work, family, sleep")

    if st.button("Save Mood Entry", type="primary", use_container_width=True):
        entry = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "mood": mood,
            "notes": notes,
            "triggers": [t.strip() for t in triggers.split(",")] if triggers else []
        }
        history.append(entry)
        save_history(history)
        st.success("✅ Mood entry saved successfully!")
        st.balloons()

# ====================== HISTORY ======================
elif page == "History":
    st.title("Mood History")
    
    if history:
        df = pd.DataFrame(history)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date', ascending=False)
        
        st.dataframe(
            df[['date', 'mood', 'notes', 'triggers']],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No entries yet. Start logging your mood!")

# ====================== MINDFULNESS ======================
elif page == "Mindfulness":
    st.title("🧘 Mindfulness & Breathing")

    import time

    exercise = st.selectbox("Choose an exercise", [
        "4-7-8 Breathing",
        "Box Breathing (4-4-4-4)",
        "Body Scan",
        "Gratitude Practice"
    ])

    breathing_exercises = {
        "4-7-8 Breathing": [
            ("🌬️ Inhale", 4),
            ("⏸️ Hold", 7),
            ("😮‍💨 Exhale", 8),
        ],
        "Box Breathing (4-4-4-4)": [
            ("🌬️ Inhale", 4),
            ("⏸️ Hold", 4),
            ("😮‍💨 Exhale", 4),
            ("⏸️ Hold", 4),
        ]
    }

    if exercise in breathing_exercises:
        rounds = st.number_input("Number of rounds", min_value=1, max_value=10, value=4)
        if st.button(f"▶️ Start {exercise}", type="primary"):
            steps = breathing_exercises[exercise]
            placeholder = st.empty()
            for r in range(int(rounds)):
                for step_name, duration in steps:
                    for remaining in range(duration, 0, -1):
                        placeholder.markdown(
                            f"""
                            <div style='text-align:center; padding:40px; background:#f0f4ff; border-radius:20px;'>
                                <h2 style='color:#555;'>Round {r+1} of {int(rounds)}</h2>
                                <h1 style='font-size:72px; margin:0;'>{step_name}</h1>
                                <h1 style='font-size:96px; color:#4a90d9; margin:10px 0;'>{remaining}</h1>
                                <p style='color:#888; font-size:18px;'>seconds</p>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        time.sleep(1)
            placeholder.markdown(
                """
                <div style='text-align:center; padding:40px; background:#e8f5e9; border-radius:20px;'>
                    <h1 style='font-size:60px;'>✅ Done!</h1>
                    <p style='font-size:22px; color:#388e3c;'>Great job! You completed the exercise. 💙</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    elif exercise == "Body Scan":
        steps = [
            ("👁️ Close your eyes and take a deep breath", 5),
            ("🧠 Focus on your head — release any tension", 5),
            ("🫁 Move to your shoulders — let them drop", 5),
            ("🫀 Notice your chest — breathe naturally", 5),
            ("🦵 Scan down to your legs — relax them", 5),
            ("🦶 Reach your feet — feel grounded", 5),
        ]
        if st.button("▶️ Start Body Scan", type="primary"):
            placeholder = st.empty()
            for step_name, duration in steps:
                for remaining in range(duration, 0, -1):
                    placeholder.markdown(
                        f"""
                        <div style='text-align:center; padding:40px; background:#fff8e1; border-radius:20px;'>
                            <h1 style='font-size:36px; color:#333;'>{step_name}</h1>
                            <h1 style='font-size:96px; color:#f9a825; margin:10px 0;'>{remaining}</h1>
                            <p style='color:#888; font-size:18px;'>seconds</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    time.sleep(1)
            placeholder.success("✅ Body scan complete. Feel the calm. 🌿")

    elif exercise == "Gratitude Practice":
        st.markdown("### 🙏 What are you grateful for today?")
        for i in range(1, 4):
            st.text_input(f"Grateful thing #{i}", key=f"gratitude_{i}")
        if st.button("Save Gratitude"):
            st.success("Beautiful! Gratitude rewires your brain for positivity. 💛")

# ====================== WELLNESS PLAN ======================
elif page == "Wellness Plan":
    st.title("Personalized 7-Day Wellness Plan")
    
    avg_mood = round(pd.DataFrame(history)['mood'].mean(), 1) if history else 6
    triggers_str = ", ".join(set([t for entry in history for t in entry.get('triggers', [])])) or "stress"
    
    if st.button("Generate My Personalized Plan", type="primary"):
        if not client:
            st.warning("⚠️ Enter your Groq API key in the sidebar to generate a wellness plan.")
        else:
            with st.spinner("Creating your plan using Groq AI..."):
                prompt = f"""
                Create a realistic and encouraging 7-day wellness plan for the user.
                Current average mood: {avg_mood}/10
                Common triggers: {triggers_str}
                Focus on: mindfulness, better sleep, stress reduction.
                Format it nicely with daily activities.
                """
                try:
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.75,
                        max_tokens=800
                    )
                    plan = response.choices[0].message.content
                    st.markdown(plan)
                except Exception as e:
                    st.error(f"Groq error: {e}")

# Footer
st.markdown("---")
st.markdown("Made with ❤️ for your mental wellness | Powered by **Groq AI**")