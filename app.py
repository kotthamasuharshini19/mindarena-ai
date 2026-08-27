import streamlit as st

# =========================================================
# FEATURE IMPORTS
# =========================================================

from features.decision_battle import (
    create_decision_battle,
    generate_battle_prompt,
    ask_openrouter
)

from features.devil_advocate import ask_devil_advocate
from features.knowledge_gap import ask_knowledge_gap
from features.adaptive_challenge import ask_adaptive_challenge
from features.revision_engine import generate_revision

from features.forgotten_knowledge import (
    generate_memory_challenge,
    evaluate_memory_answer
)

from core.auth import (
    create_user,
    login_user,
    get_user,
    update_user
)


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="MindArena AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    .main-title {
        text-align: center;
        padding: 25px 0 10px 0;
    }

    .main-title h1 {
        font-size: 46px;
        margin-bottom: 5px;
    }

    .main-title p {
        font-size: 18px;
        opacity: 0.75;
    }

    .hero {
        padding: 25px;
        border-radius: 18px;
        border: 1px solid rgba(128,128,128,0.25);
        text-align: center;
        margin: 15px 0 25px 0;
    }

    .hero h2 {
        margin-bottom: 8px;
    }

    .feature-card {
        padding: 18px;
        border-radius: 16px;
        border: 1px solid rgba(128,128,128,0.25);
        min-height: 150px;
    }

    .small-text {
        opacity: 0.7;
        font-size: 14px;
    }

    .winner {
        padding: 20px;
        border-radius: 16px;
        text-align: center;
        border: 1px solid rgba(128,128,128,0.25);
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "logged_in": False,
    "username": "",
    "mind_score": 0,
    "activities": 0,

    "memory_question": None,
    "memory_topic": "",

    "battle": None,
    "battle_prompt": "",
    "battle_result": None,

    "devil_result": None,

    "knowledge_gap_result": None,

    "adaptive_result": None,

    "revision_result": None,
    "revision_output_topic": "",
    "revision_quiz_checked": False
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# HELPER - ACTIVITY
# =========================================================

def add_activity():

    st.session_state.activities += 1

    try:

        update_user(
            st.session_state.username,
            activities=st.session_state.activities
        )

    except Exception:
        pass


# =========================================================
# LOGIN PAGE
# =========================================================

if not st.session_state.logged_in:

    st.markdown(
        """
        <div class="main-title">

        <h1>🧠 MindArena AI</h1>

        <p>Learn • Challenge • Improve</p>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="hero">

        <h2>⚔️ Enter the Arena</h2>

        <p>
        Don't just get answers.
        Challenge how you think.
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )

    login_tab, signup_tab = st.tabs(
        ["🔐 Login", "✨ Create Account"]
    )


    # =====================================================
    # LOGIN
    # =====================================================

    with login_tab:

        with st.form("login_form"):

            username = st.text_input(
                "👤 Username",
                placeholder="Enter username"
            )

            password = st.text_input(
                "🔑 Password",
                type="password",
                placeholder="Enter password"
            )

            login_submit = st.form_submit_button(
                "🔐 LOGIN",
                use_container_width=True
            )

        if login_submit:

            if not username.strip():

                st.warning(
                    "Please enter your username."
                )

            elif not password:

                st.warning(
                    "Please enter your password."
                )

            elif login_user(
                username.strip(),
                password
            ):

                st.session_state.logged_in = True
                st.session_state.username = username.strip()

                user = get_user(
                    username.strip()
                )

                if user:

                    st.session_state.mind_score = user.get(
                        "mind_score",
                        0
                    )

                    st.session_state.activities = user.get(
                        "activities",
                        0
                    )

                st.rerun()

            else:

                st.error(
                    "❌ Invalid username or password."
                )


    # =====================================================
    # CREATE ACCOUNT
    # =====================================================

    with signup_tab:

        with st.form("signup_form"):

            new_username = st.text_input(
                "👤 Choose Username",
                placeholder="Enter username"
            )

            new_password = st.text_input(
                "🔑 Create Password",
                type="password",
                placeholder="Minimum 4 characters"
            )

            confirm_password = st.text_input(
                "🔑 Confirm Password",
                type="password"
            )

            signup_submit = st.form_submit_button(
                "✨ CREATE ACCOUNT",
                use_container_width=True
            )

        if signup_submit:

            if not new_username.strip():

                st.warning(
                    "Please enter a username."
                )

            elif not new_password:

                st.warning(
                    "Please create a password."
                )

            elif len(new_password) < 4:

                st.warning(
                    "Password must contain at least 4 characters."
                )

            elif new_password != confirm_password:

                st.error(
                    "❌ Passwords do not match."
                )

            else:

                success, message = create_user(
                    new_username.strip(),
                    new_password
                )

                if success:

                    st.success(
                        "✅ Account created! "
                        "Open the Login tab and login."
                    )

                else:

                    st.error(
                        f"❌ {message}"
                    )

    st.stop()


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🧠 MindArena")

st.sidebar.caption(
    f"Welcome, {st.session_state.username} 👋"
)

st.sidebar.divider()

feature = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Home",
        "📚 Forgotten Knowledge",
        "⚔️ Decision Battle",
        "😈 Devil's Advocate",
        "🧠 Knowledge Gap",
        "🎯 Adaptive Challenge",
        "🔄 Smart Revision",
        "🏆 My Mind Score"
    ]
)

st.sidebar.divider()

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    st.session_state.logged_in = False
    st.session_state.username = ""

    st.rerun()


# =========================================================
# HOME
# =========================================================

if feature == "🏠 Home":

    st.markdown(
        """
        <div class="main-title">

        <h1>🧠 MindArena AI</h1>

        <p>Learn • Challenge • Improve</p>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="hero">

        <h2>
        Welcome back, {st.session_state.username} 👋
        </h2>

        <p>
        Choose a challenge and test your thinking.
        </p>

        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "⚔️ Activities",
            st.session_state.activities
        )

    with col2:

        st.metric(
            "🧠 Mind Score",
            f"{st.session_state.mind_score}%"
        )

    with col3:

        score = st.session_state.mind_score

        if score < 30:

            level = "🌱 Beginner"

        elif score < 70:

            level = "🔥 Thinker"

        else:

            level = "🏆 Arena Master"

        st.metric(
            "🎯 Level",
            level
        )

    st.divider()

    st.subheader("⚡ Choose Your Challenge")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown(
            """
            <div class="feature-card">

            ### 📚 Remember

            Test what you still remember
            from a topic.

            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:

        st.markdown(
            """
            <div class="feature-card">

            ### ⚔️ Decide

            Compare two choices and let
            AI judge the better option.

            </div>
            """,
            unsafe_allow_html=True
        )

    with c3:

        st.markdown(
            """
            <div class="feature-card">

            ### 😈 Challenge

            Let AI argue against your opinion.

            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown(
            """
            <div class="feature-card">

            ### 🧠 Find Gaps

            Discover what you know and
            what you are missing.

            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:

        st.markdown(
            """
            <div class="feature-card">

            ### 🎯 Adapt

            Difficulty changes according
            to your performance.

            </div>
            """,
            unsafe_allow_html=True
        )

    with c3:

        st.markdown(
            """
            <div class="feature-card">

            ### 🔄 Revise

            Get key points and test yourself
            with a quick quiz.

            </div>
            """,
            unsafe_allow_html=True
        )


# =========================================================
# FORGOTTEN KNOWLEDGE
# =========================================================

elif feature == "📚 Forgotten Knowledge":

    st.header("📚 Forgotten Knowledge")

    st.write(
        "Test your memory and discover what you remember."
    )

    st.divider()

    with st.form("memory_form"):

        topic = st.text_input(
            "📚 Topic",
            placeholder="Example: Python"
        )

        memory_submit = st.form_submit_button(
            "🧠 TEST MY MEMORY",
            use_container_width=True
        )

    if memory_submit:

        if not topic.strip():

            st.warning(
                "Please enter a topic."
            )

        else:

            with st.spinner(
                "🧠 Creating memory challenge..."
            ):

                result = generate_memory_challenge(
                    topic.strip()
                )

            st.session_state.memory_question = result
            st.session_state.memory_topic = topic.strip()

            st.session_state.pop(
                "memory_checked",
                None
            )

            add_activity()

    result = st.session_state.memory_question

    if result:

        if "error" in result:

            st.error(
                result["error"]
            )

        else:

            st.divider()

            st.subheader(
                "🧠 Memory Challenge"
            )

            with st.container(border=True):

                st.markdown(
                    f"### ❓ {result.get('question', '')}"
                )

                options = result.get(
                    "options",
                    []
                )

                if options:

                    with st.form("memory_answer_form"):

                        selected = st.radio(
                            "Choose your answer:",
                            options
                        )

                        check_memory = st.form_submit_button(
                            "✅ CHECK MEMORY",
                            use_container_width=True
                        )

                    if check_memory:

                        with st.spinner(
                            "🤖 Checking your memory..."
                        ):

                            evaluation = evaluate_memory_answer(
                                st.session_state.memory_topic,
                                result.get(
                                    "question",
                                    ""
                                ),
                                selected,
                                result.get(
                                    "correct_answer",
                                    ""
                                )
                            )

                        st.session_state.memory_checked = evaluation

            if "memory_checked" in st.session_state:

                evaluation = st.session_state.memory_checked

                status = evaluation.get(
                    "status",
                    ""
                )

                message = evaluation.get(
                    "message",
                    ""
                )

                if status == "REMEMBERED":

                    st.success(
                        f"🟢 Remembered!\n\n{message}"
                    )

                elif status == "PARTIALLY REMEMBERED":

                    st.warning(
                        f"🟡 Partially Remembered\n\n{message}"
                    )

                else:

                    st.error(
                        f"🔴 Forgotten\n\n{message}"
                    )

                st.info(
                    "💡 Correct answer: "
                    + result.get(
                        "correct_answer",
                        ""
                    )
                )


# =========================================================
# DECISION BATTLE
# =========================================================

elif feature == "⚔️ Decision Battle":

    st.header("⚔️ Decision Battle")

    st.write(
        "Two choices enter the arena. "
        "AI compares them and chooses the better option."
    )

    st.divider()

    with st.form("decision_form"):

        col1, col2 = st.columns(2)

        with col1:

            choice_a = st.text_input(
                "🅰️ Choice A",
                placeholder="Python"
            )

        with col2:

            choice_b = st.text_input(
                "🅱️ Choice B",
                placeholder="Java"
            )

        situation = st.text_area(
            "📌 Your Situation",
            placeholder=(
                "Example: I am an AI student "
                "and want to learn web development."
            )
        )

        battle_submit = st.form_submit_button(
            "⚔️ START BATTLE",
            use_container_width=True
        )

    if battle_submit:

        if not choice_a.strip():

            st.warning("Enter Choice A.")

        elif not choice_b.strip():

            st.warning("Enter Choice B.")

        elif not situation.strip():

            st.warning("Describe your situation.")

        else:

            st.session_state.battle = create_decision_battle(
                choice_a.strip(),
                choice_b.strip(),
                situation.strip()
            )

            st.session_state.battle_prompt = generate_battle_prompt(
                choice_a.strip(),
                choice_b.strip(),
                situation.strip()
            )

            st.session_state.battle_result = None

            add_activity()

            st.success(
                "⚔️ Battle started!"
            )

    battle = st.session_state.battle

    if battle:

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            with st.container(border=True):

                st.subheader("🤖 Agent A")

                st.markdown(
                    f"### {battle['choice_a']}"
                )

                st.caption("Fighter A")

        with col2:

            with st.container(border=True):

                st.subheader("🤖 Agent B")

                st.markdown(
                    f"### {battle['choice_b']}"
                )

                st.caption("Fighter B")

        st.info(
            f"📌 Situation: {battle['situation']}"
        )

        if st.button(
            "⚖️ ASK AI JUDGE",
            use_container_width=True
        ):

            with st.spinner(
                "⚖️ AI Judge is analyzing..."
            ):

                result = ask_openrouter(
                    st.session_state.battle_prompt
                )

            st.session_state.battle_result = result

        if st.session_state.battle_result:

            st.divider()

            st.subheader("🏆 AI Judge")

            with st.container(border=True):

                st.markdown(
                    st.session_state.battle_result
                )


# =========================================================
# DEVIL'S ADVOCATE
# =========================================================

elif feature == "😈 Devil's Advocate":

    st.header("😈 Devil's Advocate")

    st.write(
        "AI challenges your opinion and shows another perspective."
    )

    st.divider()

    with st.form("devil_form"):

        opinion = st.text_area(
            "💭 Your Opinion",
            placeholder=(
                "Example: Online classes are better "
                "than offline classes."
            ),
            height=130
        )

        devil_submit = st.form_submit_button(
            "😈 CHALLENGE MY OPINION",
            use_container_width=True
        )

    if devil_submit:

        if not opinion.strip():

            st.warning(
                "Enter your opinion."
            )

        else:

            with st.spinner(
                "😈 AI is challenging your thinking..."
            ):

                result = ask_devil_advocate(
                    opinion.strip()
                )

            st.session_state.devil_result = result

            add_activity()

    if st.session_state.devil_result:

        st.divider()

        st.subheader(
            "⚔️ Devil's Advocate Response"
        )

        with st.container(border=True):

            st.markdown(
                st.session_state.devil_result
            )


# =========================================================
# KNOWLEDGE GAP
# =========================================================

elif feature == "🧠 Knowledge Gap":

    st.header("🧠 Knowledge Gap")

    st.write(
        "Explain what you know. AI finds your weak and missing areas."
    )

    st.divider()

    with st.form("knowledge_gap_form"):

        topic = st.text_input(
            "📚 Topic",
            placeholder="Example: Decision Trees"
        )

        answer = st.text_area(
            "✍️ What do you know?",
            placeholder=(
                "Explain the topic in your own words..."
            ),
            height=140
        )

        gap_submit = st.form_submit_button(
            "🧠 FIND MY KNOWLEDGE GAP",
            use_container_width=True
        )

    if gap_submit:

        if not topic.strip():

            st.warning(
                "Enter a topic."
            )

        elif not answer.strip():

            st.warning(
                "Explain what you know."
            )

        else:

            with st.spinner(
                "🧠 AI is analyzing..."
            ):

                result = ask_knowledge_gap(
                    topic.strip(),
                    answer.strip()
                )

            st.session_state.knowledge_gap_result = result

            add_activity()

    result = st.session_state.knowledge_gap_result

    if result:

        if "error" in result:

            st.error(
                result["error"]
            )

        else:

            st.divider()

            st.subheader(
                "🔎 Your Knowledge Map"
            )

            col1, col2 = st.columns(2)

            with col1:

                with st.container(border=True):

                    st.subheader("❌ Missing")

                    missing = result.get(
                        "missing",
                        []
                    )

                    if missing:

                        for item in missing:

                            st.write(
                                f"• {item}"
                            )

                    else:

                        st.write(
                            "No major missing areas found."
                        )

            with col2:

                with st.container(border=True):

                    st.subheader("⚠️ Weak Areas")

                    weak = result.get(
                        "weak",
                        []
                    )

                    if weak:

                        for item in weak:

                            st.write(
                                f"• {item}"
                            )

                    else:

                        st.write(
                            "No major weak areas found."
                        )

            col1, col2 = st.columns(2)

            with col1:

                with st.container(border=True):

                    st.subheader("💡 Learn Next")

                    learn = result.get(
                        "learn",
                        []
                    )

                    if learn:

                        for item in learn:

                            st.write(
                                f"• {item}"
                            )

                    else:

                        st.write(
                            "Keep practicing."
                        )

            with col2:

                with st.container(border=True):

                    st.subheader("🎯 Challenge")

                    st.write(
                        result.get(
                            "challenge",
                            "No challenge generated."
                        )
                    )


# =========================================================
# ADAPTIVE CHALLENGE
# =========================================================

# =========================================================
# ADAPTIVE CHALLENGE
# =========================================================

elif feature == "🎯 Adaptive Challenge":

    st.header("🎯 Adaptive Challenge")

    st.write(
        "AI changes the difficulty based on your answer."
    )

    st.divider()

    # -----------------------------------------------------
    # START NEW CHALLENGE
    # -----------------------------------------------------

    with st.form("adaptive_start_form"):

        topic = st.text_input(
            "📚 Topic",
            placeholder="Example: Python"
        )

        difficulty = st.selectbox(
            "🎯 Starting Difficulty",
            [
                "Easy",
                "Medium",
                "Hard"
            ]
        )

        adaptive_submit = st.form_submit_button(
            "🎯 GENERATE CHALLENGE",
            use_container_width=True
        )

    if adaptive_submit:

        if not topic.strip():

            st.warning(
                "Enter a topic."
            )

        else:

            with st.spinner(
                "🎯 Creating challenge..."
            ):

                result = ask_adaptive_challenge(
                    topic.strip(),
                    difficulty
                )

            st.session_state.adaptive_result = result
            st.session_state.adaptive_topic_value = topic.strip()
            
            # Store the question for later evaluation
            if "question" in result:
                st.session_state.adaptive_question = result["question"]

            # Reset previous answer/evaluation
            st.session_state.adaptive_answer = ""
            st.session_state.adaptive_evaluation = None

            add_activity()

            st.rerun()


    # -----------------------------------------------------
    # SHOW CURRENT CHALLENGE
    # -----------------------------------------------------

    result = st.session_state.adaptive_result

    if result:

        if "error" in result:

            st.error(
                result["error"]
            )

        else:

            st.divider()

            # -------------------------------------------------
            # DIFFICULTY + QUESTION
            # -------------------------------------------------

            with st.container(border=True):

                current_difficulty = result.get(
                    "difficulty",
                    "Unknown"
                )

                st.caption(
                    "🎯 Current Difficulty: "
                    + current_difficulty
                )

                st.markdown(
                    "### ❓ "
                    + result.get(
                        "question",
                        ""
                    )
                )


            # -------------------------------------------------
            # HINT
            # -------------------------------------------------

            with st.expander("💡 Need a hint?"):

                st.write(
                    result.get(
                        "hint",
                        "No hint available."
                    )
                )


            # -------------------------------------------------
            # ANSWER
            # -------------------------------------------------

            with st.form("adaptive_answer_form"):

                adaptive_answer = st.text_area(
                    "✍️ Your Answer",
                    placeholder="Type your answer here...",
                    height=120
                )

                check_answer = st.form_submit_button(
                    "✅ CHECK ANSWER",
                    use_container_width=True
                )


            # -------------------------------------------------
            # CHECK ANSWER
            # -------------------------------------------------

            if check_answer:

                if not adaptive_answer.strip():

                    st.warning(
                        "Please enter your answer."
                    )

                else:

                    st.session_state.adaptive_answer = (
                        adaptive_answer.strip()
                    )

                    with st.spinner(
                        "🤖 Evaluating your answer..."
                    ):

                        evaluation = ask_adaptive_challenge(
                            st.session_state.get(
                                "adaptive_topic_value",
                                ""
                            ),
                            current_difficulty,
                            answer=adaptive_answer.strip(),
                            question=st.session_state.get(
                                "adaptive_question",
                                ""
                            )
                        )

                    st.session_state.adaptive_evaluation = evaluation

                    st.rerun()


            # -------------------------------------------------
            # SHOW EVALUATION
            # -------------------------------------------------

            evaluation = st.session_state.get(
                "adaptive_evaluation"
            )

            if evaluation:

                st.divider()

                st.subheader(
                    "📊 Answer Evaluation"
                )

                if "error" in evaluation:

                    st.error(
                        evaluation["error"]
                    )

                else:

                    # -----------------------------------------
                    # Try to identify result from AI response
                    # -----------------------------------------

                    status = str(
                        evaluation.get(
                            "status",
                            evaluation.get(
                                "result",
                                evaluation.get(
                                    "evaluation",
                                    ""
                                )
                            )
                        )
                    ).strip().lower()


                    # -----------------------------------------
                    # CORRECT
                    # -----------------------------------------

                    if (
                        "correct" in status
                        and "incorrect" not in status
                    ):

                        st.success(
                            "🎉 CORRECT!"
                        )

                        st.balloons()


                    # -----------------------------------------
                    # WRONG
                    # -----------------------------------------

                    elif (
                        "wrong" in status
                        or "incorrect" in status
                        or "wrong" in str(evaluation).lower()
                    ):

                        st.error(
                            "❌ INCORRECT"
                        )


                    # -----------------------------------------
                    # PARTIAL
                    # -----------------------------------------

                    elif (
                        "partial" in status
                        or "partially" in status
                    ):

                        st.warning(
                            "🟡 PARTIALLY CORRECT"
                        )


                    # -----------------------------------------
                    # GENERAL AI FEEDBACK
                    # -----------------------------------------

                    feedback = evaluation.get(
                        "feedback",
                        evaluation.get(
                            "message",
                            evaluation.get(
                                "explanation",
                                ""
                            )
                        )
                    )

                    if feedback:

                        st.info(
                            "💬 Feedback\n\n"
                            + str(feedback)
                        )


                    # -----------------------------------------
                    # CORRECT ANSWER
                    # -----------------------------------------

                    correct_answer = evaluation.get(
                        "correct_answer",
                        ""
                    )

                    if correct_answer:

                        st.success(
                            "💡 Correct Answer: "
                            + str(correct_answer)
                        )


                    # -----------------------------------------
                    # NEXT LEVEL
                    # -----------------------------------------

                    st.write("")

                    if st.button(
                        "➡️ NEXT LEVEL",
                        use_container_width=True
                    ):

                        with st.spinner(
                            "🎯 Adjusting difficulty..."
                        ):

                            next_result = ask_adaptive_challenge(
                                st.session_state.get(
                                    "adaptive_topic_value",
                                    ""
                                ),
                                current_difficulty
                            )

                        st.session_state.adaptive_result = (
                            next_result
                        )

                        # Store the new question for later evaluation
                        if "question" in next_result:
                            st.session_state.adaptive_question = (
                                next_result["question"]
                            )

                        st.session_state.adaptive_evaluation = (
                            None
                        )

                        st.session_state.adaptive_answer = (
                            ""
                        )

                        st.rerun()
# =========================================================
# SMART REVISION
# =========================================================

elif feature == "🔄 Smart Revision":

    st.header("🔄 Smart Revision")

    st.write(
        "Get important points and test yourself with a quick quiz."
    )

    st.divider()

    with st.form("revision_form"):

        topic = st.text_input(
            "📚 What do you want to revise?",
            placeholder="Example: Decision Trees"
        )

        revision_submit = st.form_submit_button(
            "🔄 CREATE REVISION",
            use_container_width=True
        )

    if revision_submit:

        if not topic.strip():

            st.warning(
                "Please enter a topic."
            )

        else:

            with st.spinner(
                "🔄 Creating revision..."
            ):

                result = generate_revision(
                    topic.strip()
                )

            st.session_state.revision_result = result
            st.session_state.revision_output_topic = topic.strip()
            st.session_state.revision_quiz_checked = False

            add_activity()

    result = st.session_state.revision_result

    if result:

        if "error" in result:

            st.error(
                result["error"]
            )

        else:

            st.divider()

            revision_topic = st.session_state.revision_output_topic

            st.subheader(
                f"🧠 {revision_topic}"
            )

            # ---------------------------------------------
            # KEY POINTS
            # ---------------------------------------------

            with st.container(border=True):

                st.subheader(
                    "📌 Key Points"
                )

                points = result.get(
                    "key_points",
                    []
                )

                if points:

                    for point in points:

                        st.write(
                            f"• {point}"
                        )

                else:

                    st.write(
                        "No key points generated."
                    )

            # ---------------------------------------------
            # REMEMBER
            # ---------------------------------------------

            with st.container(border=True):

                st.subheader(
                    "🧠 Remember"
                )

                st.info(
                    result.get(
                        "remember",
                        "No memory tip."
                    )
                )

            # ---------------------------------------------
            # QUIZ
            # ---------------------------------------------

            with st.container(border=True):

                st.subheader(
                    "🎯 Quick Quiz"
                )

                st.write(
                    result.get(
                        "quiz",
                        "No quiz available."
                    )
                )

                options = result.get(
                    "options",
                    []
                )

                correct_answer = result.get(
                    "correct_answer",
                    ""
                )

                if len(options) == 4:

                    with st.form("revision_quiz_form"):

                        selected = st.radio(
                            "Choose your answer:",
                            options
                        )

                        check_answer = st.form_submit_button(
                            "✅ CHECK ANSWER",
                            use_container_width=True
                        )

                    if check_answer:

                        st.session_state.revision_quiz_checked = True

                        if selected == correct_answer:

                            st.success(
                                "🎉 Correct! Great job."
                            )

                        else:

                            st.error(
                                "❌ Not quite."
                            )

                            st.info(
                                "💡 Correct answer: "
                                + correct_answer
                            )

                else:

                    st.warning(
                        "Quiz options were not generated. "
                        "Please create the revision again."
                    )


# =========================================================
# MIND SCORE
# =========================================================

elif feature == "🏆 My Mind Score":

    st.header("🏆 My Mind Score")

    st.write(
        "Your MindArena progress."
    )

    st.divider()

    score = st.session_state.mind_score
    activities = st.session_state.activities

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "🧠 Mind Score",
            f"{score}%"
        )

    with col2:

        st.metric(
            "⚔️ Activities",
            activities
        )

    with col3:

        if score < 30:

            level = "🌱 Beginner"

        elif score < 70:

            level = "🔥 Thinker"

        else:

            level = "🏆 Arena Master"

        st.metric(
            "🎯 Level",
            level
        )

    st.divider()

    st.subheader(
        "Your Progress"
    )

    st.progress(
        min(max(score / 100, 0), 1)
    )

    if score < 30:

        st.info(
            "🌱 Keep challenging yourself. "
            "Every challenge helps you improve."
        )

    elif score < 70:

        st.info(
            "🔥 Good progress! Keep testing "
            "different areas of your thinking."
        )

    else:

        st.success(
            "🏆 Excellent! You are becoming an Arena Master."
        )

    st.divider()

    st.caption(
        "🧠 MindArena AI • Learn • Challenge • Improve"
    )