"""
app.py - Auto Data Analyst: Chat with CSV
Main Streamlit application entry point.
"""

import io
import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    call_llm,
    execute_code,
    detect_date_columns,
    get_column_summary,
    generate_example_questions,
    DEFAULT_MODEL,
)

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Auto Data Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS — refined dark analytical theme
# ─────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

    /* Base */
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background: #0d0f14;
        color: #e8eaf0;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #111318 !important;
        border-right: 1px solid #1e2028;
    }
    [data-testid="stSidebar"] * {
        color: #c8cad4 !important;
    }

    /* Header / Title */
    .main-title {
        font-family: 'Syne', sans-serif;
        font-weight: 800;
        font-size: 2.4rem;
        background: linear-gradient(135deg, #6ee7b7 0%, #3b82f6 50%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: -0.02em;
        line-height: 1.1;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-family: 'DM Mono', monospace;
        font-size: 0.8rem;
        color: #555b6e;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 2rem;
    }

    /* Cards */
    .card {
        background: #13151c;
        border: 1px solid #1e2230;
        border-radius: 12px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 1rem;
    }
    .card-accent {
        border-left: 3px solid #3b82f6;
    }

    /* Chat bubbles */
    .chat-user {
        background: #1a2540;
        border: 1px solid #253558;
        border-radius: 12px 12px 4px 12px;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.93rem;
        color: #c8d8f8;
    }
    .chat-assistant {
        background: #131a14;
        border: 1px solid #1e3022;
        border-radius: 12px 12px 12px 4px;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.93rem;
        color: #b8e8c8;
    }
    .chat-label {
        font-family: 'DM Mono', monospace;
        font-size: 0.65rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 0.3rem;
        opacity: 0.5;
    }

    /* Insight box */
    .insight-box {
        background: linear-gradient(135deg, #0f1e2f 0%, #0d1a28 100%);
        border: 1px solid #1e3a5a;
        border-left: 3px solid #3b82f6;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        font-size: 0.92rem;
        color: #a8c8f0;
        line-height: 1.65;
    }

    /* Pill tags */
    .pill {
        display: inline-block;
        background: #1a1e2c;
        border: 1px solid #2a2e40;
        border-radius: 99px;
        padding: 0.2rem 0.7rem;
        font-family: 'DM Mono', monospace;
        font-size: 0.7rem;
        color: #6b7280;
        margin: 0.15rem 0.1rem;
    }
    .pill-green { border-color: #1e4d2b; color: #4ade80; background: #0f2a18; }
    .pill-blue  { border-color: #1e3a5a; color: #60a5fa; background: #0d1e30; }
    .pill-purple{ border-color: #3a1e5a; color: #c084fc; background: #1e0d30; }

    /* Example question button */
    .stButton > button {
        background: #13151c !important;
        color: #8b9cb8 !important;
        border: 1px solid #1e2535 !important;
        border-radius: 8px !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 0.83rem !important;
        padding: 0.45rem 0.9rem !important;
        transition: all 0.15s ease !important;
        text-align: left !important;
        width: 100% !important;
    }
    .stButton > button:hover {
        border-color: #3b82f6 !important;
        color: #93c5fd !important;
        background: #0f1624 !important;
    }

    /* Input */
    .stTextInput > div > input, .stTextArea > div > textarea {
        background: #13151c !important;
        border: 1px solid #1e2230 !important;
        color: #e8eaf0 !important;
        border-radius: 8px !important;
        font-family: 'DM Sans', sans-serif !important;
    }
    .stTextInput > div > input:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 2px rgba(59,130,246,0.15) !important;
    }

    /* Selectbox */
    .stSelectbox > div > div {
        background: #13151c !important;
        border: 1px solid #1e2230 !important;
        color: #e8eaf0 !important;
        border-radius: 8px !important;
    }

    /* Dataframe */
    [data-testid="stDataFrame"] {
        border: 1px solid #1e2230;
        border-radius: 8px;
        overflow: hidden;
    }

    /* Divider */
    hr { border-color: #1e2230 !important; }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 4px; height: 4px; }
    ::-webkit-scrollbar-track { background: #0d0f14; }
    ::-webkit-scrollbar-thumb { background: #2a2e40; border-radius: 2px; }

    /* File uploader */
    [data-testid="stFileUploader"] {
        border: 1.5px dashed #1e2535 !important;
        border-radius: 12px !important;
        background: #0f1118 !important;
    }

    /* Metric */
    [data-testid="stMetric"] {
        background: #13151c;
        border: 1px solid #1e2230;
        border-radius: 10px;
        padding: 0.8rem;
    }

    /* Hide streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "df" not in st.session_state:
    st.session_state.df = None
if "summary" not in st.session_state:
    st.session_state.summary = None
if "example_questions" not in st.session_state:
    st.session_state.example_questions = []
if "pending_query" not in st.session_state:
    st.session_state.pending_query = ""


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<div class="main-title" style="font-size:1.5rem">📊 Data Analyst</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sub-title">AI-Powered CSV Chat</div>', unsafe_allow_html=True)

    st.markdown("### ⚙️ Configuration")

    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        placeholder="sk-or-...",
        help="Get your key at openrouter.ai",
    )

    model_choice = st.selectbox(
        "Model",
        options=[
            "openai/gpt-4o-mini",
            "openai/gpt-4o",
            "anthropic/claude-3-haiku",
            "anthropic/claude-3.5-sonnet",
            "google/gemini-flash-1.5",
            "meta-llama/llama-3.1-8b-instruct",
        ],
        index=0,
        help="Select the LLM to power your analysis",
    )

    st.markdown("---")
    st.markdown("### 📂 Upload Data")

    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"],
        help="Upload any CSV file to start chatting with your data",
    )

    if st.session_state.df is not None:
        st.markdown("---")
        st.markdown("### 📌 Dataset Info")
        s = st.session_state.summary
        rows, cols = s["shape"]
        st.metric("Rows", f"{rows:,}")
        st.metric("Columns", cols)

        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()


# ─────────────────────────────────────────────
# FILE PROCESSING
# ─────────────────────────────────────────────
if uploaded_file and (
    st.session_state.df is None
    or uploaded_file.name != st.session_state.get("uploaded_filename", "")
):
    with st.spinner("⏳ Loading and analysing your dataset…"):
        try:
            df = pd.read_csv(uploaded_file)
            df = detect_date_columns(df)
            summary = get_column_summary(df)
            example_qs = generate_example_questions(df)

            st.session_state.df = df
            st.session_state.summary = summary
            st.session_state.example_questions = example_qs
            st.session_state.uploaded_filename = uploaded_file.name
            st.session_state.chat_history = []
        except Exception as e:
            st.error(f"Failed to read CSV: {e}")


# ─────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────
st.markdown('<div class="main-title">Auto Data Analyst</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Chat with your CSV data using AI</div>',
    unsafe_allow_html=True,
)

if st.session_state.df is None:
    # ── Landing state ──
    st.markdown(
        """
        <div class="card" style="text-align:center; padding: 3rem 2rem;">
            <div style="font-size:3rem; margin-bottom:1rem">📂</div>
            <div style="font-family:'Syne',sans-serif; font-size:1.3rem; color:#c8cad4; margin-bottom:0.5rem">
                Upload a CSV file to get started
            </div>
            <div style="font-size:0.85rem; color:#4a5060; max-width:400px; margin:auto;">
                Upload any CSV file from the sidebar, then ask questions in plain English.
                The AI will analyse your data and generate insights and charts automatically.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    features = [
        ("🤖", "AI-Powered", "Natural language queries powered by state-of-the-art LLMs"),
        ("📈", "Auto Charts", "Plotly visualizations generated automatically from your data"),
        ("🔒", "Safe Execution", "Sandboxed code execution — no system access, ever"),
    ]
    for col, (icon, title, desc) in zip([col1, col2, col3], features):
        with col:
            st.markdown(
                f'<div class="card" style="text-align:center">'
                f'<div style="font-size:1.8rem">{icon}</div>'
                f'<div style="font-family:\'Syne\',sans-serif;font-weight:700;font-size:0.95rem;margin:0.4rem 0;color:#c8cad4">{title}</div>'
                f'<div style="font-size:0.78rem;color:#555b6e;line-height:1.5">{desc}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )

else:
    df = st.session_state.df
    summary = st.session_state.summary

    # ── Dataset Preview ──
    with st.expander("📋 Dataset Preview", expanded=True):
        tab1, tab2, tab3 = st.tabs(["First 5 Rows", "Column Info", "Statistics"])

        with tab1:
            st.dataframe(df.head(), use_container_width=True)

        with tab2:
            col_data = []
            for col in df.columns:
                dtype = str(df[col].dtype)
                nulls = df[col].isnull().sum()
                unique = df[col].nunique()
                col_data.append({
                    "Column": col,
                    "Type": dtype,
                    "Nulls": nulls,
                    "Unique": unique,
                    "Sample": str(df[col].dropna().iloc[0]) if not df[col].dropna().empty else "—",
                })
            st.dataframe(pd.DataFrame(col_data), use_container_width=True, hide_index=True)

        with tab3:
            numeric_df = df.select_dtypes(include="number")
            if not numeric_df.empty:
                st.dataframe(numeric_df.describe().round(2), use_container_width=True)
            else:
                st.info("No numeric columns found for statistics.")

    # ── Example questions ──
    if st.session_state.example_questions:
        st.markdown(
            '<div style="font-family:\'DM Mono\',monospace;font-size:0.72rem;'
            'letter-spacing:0.1em;text-transform:uppercase;color:#555b6e;margin-bottom:0.5rem">'
            "💡 Suggested Questions</div>",
            unsafe_allow_html=True,
        )
        eq_cols = st.columns(len(st.session_state.example_questions))
        for i, (col, q) in enumerate(zip(eq_cols, st.session_state.example_questions)):
            with col:
                if st.button(f"→ {q}", key=f"eq_{i}"):
                    st.session_state.pending_query = q
                    st.rerun()

    st.markdown("---")

    # ── Chat History ──
    if st.session_state.chat_history:
        st.markdown(
            '<div style="font-family:\'DM Mono\',monospace;font-size:0.72rem;'
            'letter-spacing:0.1em;text-transform:uppercase;color:#555b6e;margin-bottom:0.8rem">'
            "💬 Conversation</div>",
            unsafe_allow_html=True,
        )
        for entry in st.session_state.chat_history:
            # User bubble
            st.markdown(
                f'<div class="chat-label" style="color:#3b82f6">You</div>'
                f'<div class="chat-user">{entry["query"]}</div>',
                unsafe_allow_html=True,
            )
            # Assistant bubble
            st.markdown(
                '<div class="chat-label" style="color:#4ade80">Analyst</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="insight-box">{entry["analysis"]}</div>',
                unsafe_allow_html=True,
            )

            # Table result
            if entry.get("result") is not None:
                result = entry["result"]
                if isinstance(result, pd.DataFrame):
                    st.dataframe(result, use_container_width=True)
                elif isinstance(result, pd.Series):
                    st.dataframe(result.to_frame(), use_container_width=True)
                else:
                    st.markdown(
                        f'<div class="card" style="font-family:\'DM Mono\',monospace;'
                        f'font-size:0.85rem;color:#a8c8f0">{result}</div>',
                        unsafe_allow_html=True,
                    )

            # Chart
            if entry.get("fig") is not None:
                st.plotly_chart(entry["fig"], use_container_width=True)

            if entry.get("error"):
                st.warning(f"⚠️ {entry['error']}")

            st.markdown("<br>", unsafe_allow_html=True)

    # ── Query Input ──
    st.markdown(
        '<div style="font-family:\'DM Mono\',monospace;font-size:0.72rem;'
        'letter-spacing:0.1em;text-transform:uppercase;color:#555b6e;margin-bottom:0.5rem">'
        "🔍 Ask a Question</div>",
        unsafe_allow_html=True,
    )

    query_value = st.session_state.pending_query
    st.session_state.pending_query = ""

    with st.form("query_form", clear_on_submit=True):
        user_query = st.text_input(
            label="query",
            value=query_value,
            placeholder="e.g. What is the average sales by region? Show a bar chart.",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("✦ Analyse", use_container_width=True)

    # ─────────────────────────────────────────────
    # PROCESS QUERY
    # ─────────────────────────────────────────────
    if submitted and user_query.strip():
        if not api_key:
            st.error("🔑 Please enter your OpenRouter API key in the sidebar.")
            st.stop()

        with st.spinner("🤖 Thinking…"):
            sample_str = df.head(3).to_string(index=False)

            llm_response = call_llm(
                user_query=user_query,
                columns=summary["columns"],
                dtypes=summary["dtypes"],
                sample_data=sample_str,
                api_key=api_key,
                model=model_choice,
            )

        if not llm_response["success"]:
            st.error(f"LLM Error: {llm_response['error']}")
            st.info("💡 Try rephrasing your question or check your API key.")
            st.stop()

        llm_data = llm_response["data"]
        analysis_text = llm_data.get("analysis", "No analysis returned.")
        code_str = llm_data.get("code", "")
        chart_type = llm_data.get("chart", "none").lower().strip()

        # Execute code
        exec_result = None
        exec_error = None
        fig = None

        if code_str:
            with st.spinner("⚙️ Running analysis…"):
                exec_out = execute_code(code_str, df)

            if exec_out["success"]:
                exec_result = exec_out["result"]
            else:
                exec_error = exec_out["error"]

        # Build chart
        if chart_type != "none" and exec_result is not None:
            try:
                PLOTLY_THEME = dict(
                    template="plotly_dark",
                    paper_bgcolor="#13151c",
                    plot_bgcolor="#0d0f14",
                    font=dict(family="DM Sans", color="#c8cad4"),
                )

                result_df = None
                if isinstance(exec_result, pd.DataFrame):
                    result_df = exec_result
                elif isinstance(exec_result, pd.Series):
                    result_df = exec_result.reset_index()
                    result_df.columns = [str(c) for c in result_df.columns]

                if result_df is not None and len(result_df.columns) >= 1:
                    x_col = result_df.columns[0]
                    y_col = result_df.columns[1] if len(result_df.columns) > 1 else result_df.columns[0]

                    if chart_type == "bar":
                        fig = px.bar(result_df, x=x_col, y=y_col, **PLOTLY_THEME)
                    elif chart_type == "line":
                        fig = px.line(result_df, x=x_col, y=y_col, **PLOTLY_THEME)
                    elif chart_type == "pie":
                        fig = px.pie(result_df, names=x_col, values=y_col, **PLOTLY_THEME)
                    elif chart_type == "scatter":
                        fig = px.scatter(result_df, x=x_col, y=y_col, **PLOTLY_THEME)
                    elif chart_type == "histogram":
                        fig = px.histogram(result_df, x=x_col, **PLOTLY_THEME)

                    if fig:
                        fig.update_layout(
                            margin=dict(l=20, r=20, t=30, b=20),
                            colorway=["#3b82f6", "#6ee7b7", "#a78bfa", "#f59e0b", "#f87171"],
                        )

            except Exception as e:
                exec_error = (exec_error or "") + f"\nChart error: {e}"

        # Store in history
        st.session_state.chat_history.append({
            "query": user_query,
            "analysis": analysis_text,
            "result": exec_result,
            "fig": fig,
            "error": exec_error,
        })

        st.rerun()