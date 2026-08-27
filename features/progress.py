import streamlit as st


def initialize_progress():

    if "mind_score" not in st.session_state:
        st.session_state.mind_score = 0

    if "activities" not in st.session_state:
        st.session_state.activities = 0

    if "topics" not in st.session_state:
        st.session_state.topics = set()

    if "decision_score" not in st.session_state:
        st.session_state.decision_score = 0

    if "critical_score" not in st.session_state:
        st.session_state.critical_score = 0

    if "knowledge_score" not in st.session_state:
        st.session_state.knowledge_score = 0

    if "adaptability_score" not in st.session_state:
        st.session_state.adaptability_score = 0

    if "memory_score" not in st.session_state:
        st.session_state.memory_score = 0


def add_activity(topic=None):

    st.session_state.activities += 1

    if topic:
        st.session_state.topics.add(topic)


def calculate_level(score):

    if score >= 90:
        return "🧠 Master Thinker"

    elif score >= 75:
        return "🔥 Advanced Thinker"

    elif score >= 50:
        return "⚡ Thinker"

    else:
        return "🌱 Beginner"


def show_dashboard():

    st.header("🏆 Your Mind Arena")

    score = st.session_state.mind_score

    level = calculate_level(score)

    st.markdown(
        f"""
        <div style="
            padding:25px;
            border-radius:20px;
            text-align:center;
            background:linear-gradient(
                135deg,
                rgba(80,80,120,0.35),
                rgba(30,30,60,0.5)
            );
        ">

        <h1>🧠 {score}%</h1>

        <h3>{level}</h3>

        <p>Your current thinking performance</p>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "🔥 Activities",
            st.session_state.activities
        )

    with col2:

        st.metric(
            "📚 Topics",
            len(st.session_state.topics)
        )

    st.divider()

    st.subheader("📊 Thinking Skills")

    skills = {
        "⚔️ Decision Making":
            st.session_state.decision_score,

        "😈 Critical Thinking":
            st.session_state.critical_score,

        "🧠 Knowledge":
            st.session_state.knowledge_score,

        "🎯 Adaptability":
            st.session_state.adaptability_score,

        "🔄 Memory":
            st.session_state.memory_score
    }

    for skill, value in skills.items():

        st.write(
            f"**{skill} — {value}%**"
        )

        st.progress(
            min(value, 100) / 100
        )

    st.divider()

    st.info(
        "💡 Your Mind Score improves as you "
        "challenge yourself across different features."
    )