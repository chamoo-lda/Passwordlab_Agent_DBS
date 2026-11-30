import sqlite3
import sys
from pathlib import Path
from typing import Literal
import pandas as pd
import streamlit as st

_ROOT = str(Path(__file__).resolve().parent.parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from passwordlab.config import DB_PATH, DATA_DIR, LAB_BASE_URL, DEFAULT_MAX_ATTEMPTS
from passwordlab.graph import build_graph, LabState
from passwordlab.generators import generate_bopscrk_wordlist

# Setup page config
st.set_page_config(page_title="PasswordLab Dashboard")

# Initialize Session State for Chat History
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = [
        {"role": "assistant", "content": "Hello! I am your PasswordLab assistant. Ask me questions about your experiment results, success rates, or defensive recommendations!"}
    ]

# Title & Description
st.title("PasswordLab — Experiment & Learning Dashboard")
st.caption("Synthetic localhost security testing and educational simulator.")

# --- Sidebar: Guidelines & Instructions ---
with st.sidebar:
    st.header(":material/school: Lab instructions")
    st.markdown("""
    Welcome to the **PasswordLab Laboratory**!
    This application simulates and evaluates credential resilience using a local LangGraph-driven agent.

    ### :material/security: Safety Rules
    - **Target constraint**: Only `http://127.0.0.1:8000` (localhost) is allowed.
    - **No production accounts**: All operations use synthetic profiles (`student01` - `student05`).
    - **Throttles**: Hard limits restrict experiments to prevent resource exhaustion.

    ### :material/menu_book: Student Guide Reference
    - **Dictionary attack**: Tests list of commonly used words.
    - **Brute-force attack**: Systematically generates every permutation from a given alphabet (`abc123`).
    """)

# Ensure DB exists
if not DB_PATH.exists():
    from passwordlab.storage import connect
    connect()

# Load DB helper
def load_data():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query("SELECT * FROM experiments ORDER BY id DESC", conn)

df = load_data()

# Create Tabs
tab_overview, tab_simulation, tab_gen, tab_chat = st.tabs([
    ":material/dashboard: Overview & metrics",
    ":material/play_circle: Run simulation",
    ":material/build: Wordlist generator (Bopscrk)",
    ":material/chat: Chat assistant"
])

# ==================== TAB 1: OVERVIEW ====================
with tab_overview:
    if df.empty:
        st.info("No experiments recorded yet. Head over to the **Run simulation** tab to trigger your first run!")
    else:
        a, b, c = st.columns(3)
        a.metric("Total experiments", len(df))
        b.metric("Total attempts", int(df["attempts"].sum()))
        c.metric("Successful authentications", int(df["successes"].sum()))

        st.subheader("Experiment history")
        st.dataframe(df, width="stretch")

        st.subheader("Attempts vs success by simulation mode")
        summary = df.groupby("mode", as_index=False)[["attempts", "successes"]].sum()
        st.bar_chart(summary.set_index("mode"))

        st.subheader("Defensive interpretation")
        st.markdown("""
        - **Dictionary success**: Indicates predictable or common passwords are vulnerable.
        - **Brute-force feasibility**: Depends on search-space size, progressive delays, and password length.
        - **Mitigation strategies**: Enforce MFA, progressive lockout delays, and secure PBKDF2 hashing.
        """)

# ==================== TAB 2: RUN SIMULATION ====================
with tab_simulation:
    st.header(":material/settings: Configure simulation agent")

    # 1. Host settings
    host_url = st.text_input("Target host URL", value=LAB_BASE_URL, help="Must be http://127.0.0.1:8000")

    # 2. Wordlist Selection
    available_wordlists = [f.name for f in DATA_DIR.glob("*.txt")] if DATA_DIR.exists() else []
    selected_wordlist_path: Path | None = None
    if available_wordlists:
        selected_wordlist = st.selectbox("Select dictionary wordlist", available_wordlists)
        selected_wordlist_path = DATA_DIR / selected_wordlist
    else:
        st.warning("No custom wordlists found in data/ directory. Using default.")

    # 3. Parameters
    col1, col2 = st.columns(2)
    with col1:
        simulation_mode = st.segmented_control(
            "Attack simulation mode",
            options=["dictionary", "brute_force"],
            default="dictionary"
        )
    with col2:
        max_attempts = st.slider("Maximum attempts limit", min_value=10, max_value=2000, value=DEFAULT_MAX_ATTEMPTS, step=50)

    # 4. Confirmation Constraint
    confirm_checkbox = st.checkbox("Confirm host is synthetic local laboratory", value=False)

    if st.button("Start simulation agent", type="primary", width="stretch"):
        if not confirm_checkbox:
            st.error("You must authorize the execution by checking the confirmation box.")
        elif simulation_mode not in ("dictionary", "brute_force"):
            st.error("Please select a valid attack simulation mode.")
        else:
            with st.spinner("LangGraph attacker agent executing state transitions..."):
                try:
                    # Run the LangGraph simulation compiled workflow
                    graph = build_graph()
                    mode: Literal["dictionary", "brute_force"] = (
                        "brute_force" if simulation_mode == "brute_force" else "dictionary"
                    )
                    initial_state: LabState = {
                        "mode": mode,
                        "target": host_url,
                        "max_attempts": max_attempts,
                        "confirmed": True,
                        "wordlist_path": selected_wordlist_path,
                    }
                    result = graph.invoke(initial_state)

                    if result.get("status") == "rejected" or result.get("error"):
                        st.error(f"Simulation Rejected: {result.get('error', 'Unknown Error')}")
                    else:
                        st.success("Simulation finished successfully!")
                        st.text_area("LangGraph workflow report", value=result.get("report", ""), height=250)

                        # Trigger data reload
                        st.rerun()
                except Exception as e:
                    st.error(f"Error executing agent: {str(e)}")

# ==================== TAB 3: WORDLIST GENERATOR (BOPSCRK) ====================
with tab_gen:
    st.header(":material/build: Smart Wordlist Generator")
    st.caption("Generate targeted custom wordlists using bopscrk from seed keywords, names, or phrases.")
    st.markdown("""
    This tool helps create custom dictionary wordlists for dictionary-mode simulations based on target-specific keywords.
    Generated wordlists are saved to `data/` and immediately available for selection in the **Run simulation** tab.

    **Note:** Wordlists are generated locally and only intended for the synthetic localhost lab.
    """)

    gen_seed = st.text_input("Seed words (comma-separated)", placeholder="e.g. admin, student, lab, 2026")
    gen_min = st.number_input("Minimum word length", min_value=1, max_value=32, value=3)
    gen_max = st.number_input("Maximum word length", min_value=1, max_value=64, value=16)
    gen_case = st.checkbox("Enable case transformations", value=True)
    gen_leet = st.checkbox("Enable leet transformations", value=True)

    if st.button("Generate custom wordlist", type="primary", width="stretch"):
        if not gen_seed:
            st.error("Please provide at least one seed word.")
        else:
            seed_list = [w.strip() for w in gen_seed.split(",") if w.strip()]
            out_name = f"custom_{seed_list[0]}_{__import__('time').time_ns()}.txt"
            try:
                gen_path = generate_bopscrk_wordlist(
                    seed_words=seed_list,
                    output_filename=out_name,
                    min_len=int(gen_min),
                    max_len=int(gen_max),
                    case=gen_case,
                    leet=gen_leet,
                )
                st.success(f"Wordlist generated successfully: {gen_path.name}")
                st.rerun()
            except Exception as exc:
                st.error(f"Failed to generate wordlist: {exc}")

    st.divider()
    st.subheader("Available wordlists in data/")
    for wordlist_file in DATA_DIR.glob("*.txt"):
        st.caption(f"- {wordlist_file.name}")

# ==================== TAB 4: CHAT ASSISTANT ====================
with tab_chat:
    st.header(":material/chat: Interactive learning assistant")
    st.caption("Ask questions about security, brute-force mathematics, defensive controls, or database metrics.")

    # Render chat history
    for message in st.session_state["chat_history"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Collect input
    if user_query := st.chat_input("Ask a question (e.g., 'What is our attack success rate?')"):
        # Append user message
        st.session_state["chat_history"].append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)

        # Generate smart contextual response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing laboratory metrics and guidelines..."):
                response_content = ""
                query_lower = user_query.lower()

                # Refresh metrics from DB for chat responses
                df_current = load_data()
                total_runs = len(df_current)
                total_attempts = df_current["attempts"].sum() if total_runs > 0 else 0
                total_successes = df_current["successes"].sum() if total_runs > 0 else 0
                success_rate = (total_successes / total_attempts * 100) if total_attempts > 0 else 0.0

                if "success" in query_lower or "rate" in query_lower or "stat" in query_lower:
                    response_content = f"""
                    Based on current records in the local SQLite database:
                    - **Total runs conducted**: {total_runs}
                    - **Accumulated attempts**: {total_attempts:,}
                    - **Successful authentications**: {total_successes}
                    - **Overall observed success rate**: **{success_rate:.2f}%**
                    """
                elif "brute" in query_lower or "math" in query_lower or "alphabet" in query_lower:
                    response_content = """
                    In brute-force mode, the lab operates with:
                    - **Alphabet**: `abc123` (6 characters)
                    - **Formula**: The total search space grows exponentially: $A^L$, where $A$ is alphabet size and $L$ is password length.
                    - For length 1: $6^1 = 6$
                    - For length 3: $6^3 = 216$
                    - For length 5: $6^5 = 7,776$ candidates!

                    This demonstrates why password length is the most significant deterrent against brute-force attempts.
                    """
                elif "defense" in query_lower or "secure" in query_lower or "mitigate" in query_lower or "protect" in query_lower:
                    response_content = """
                    Here are the **Top 5 Defensive Security Controls** validated by this laboratory:
                    1. **Multi-Factor Authentication (MFA)**: Renders guessed credentials useless on their own.
                    2. **Rate Limiting & Lockout Delays**: Directly prevents fast, automated brute-force attacks by throttling inputs.
                    3. **Breached Password Screening**: Blocks users from selecting common, leaked dictionary words.
                    4. **Secure Password Storage**: Uses strong key derivation functions (e.g., PBKDF2, Argon2) with high iteration counts and unique salts.
                    5. **Password Managers**: Promotes the use of long, complex, and unique credentials.
                    """
                else:
                    response_content = f"""
                    I can assist you with your PasswordLab learning. Here are some quick stats:
                    - We have logged **{total_runs} experiments** with **{total_attempts:,} total attempts**.
                    - If you would like to test defenses, head over to the **Run simulation** tab to try dictionary or brute-force modes.

                    Try asking:
                    - *"How does brute-force math work?"*
                    - *"What is our overall attack success rate?"*
                    - *"Give me defensive recommendations to secure login endpoints."*
                    """

                st.markdown(response_content)
                st.session_state["chat_history"].append({"role": "assistant", "content": response_content})
