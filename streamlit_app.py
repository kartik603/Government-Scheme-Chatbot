from pathlib import Path

import pandas as pd
import streamlit as st

from chatbot import build_chatbot


st.set_page_config(
    page_title="Government Schemes Chatbot",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(16,185,129,0.14), transparent 28%),
                radial-gradient(circle at top right, rgba(249,115,22,0.12), transparent 24%),
                linear-gradient(180deg, #07111f 0%, #0f172a 22%, #12233f 55%, #111827 100%);
            color: #e5eefb;
        }
        .hero {
            padding: 2rem;
            border-radius: 24px;
            color: white;
            background:
                linear-gradient(135deg, rgba(6,182,212,0.98) 0%, rgba(37,99,235,0.98) 38%, rgba(124,58,237,0.98) 72%, rgba(249,115,22,0.95) 100%);
            box-shadow: 0 22px 60px rgba(2, 6, 23, 0.38);
            margin-bottom: 1rem;
            border: 1px solid rgba(255,255,255,0.16);
        }
        .hero h1 {
            margin: 0;
            font-size: 3rem;
            line-height: 1.05;
        }
        .hero p {
            margin: 0.7rem 0 0;
            opacity: 0.95;
            font-size: 1.05rem;
        }
        .chips {
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
            margin-top: 1rem;
        }
        .chip {
            background: rgba(255,255,255,0.14);
            border: 1px solid rgba(255,255,255,0.28);
            color: white;
            padding: 0.35rem 0.8rem;
            border-radius: 999px;
            font-size: 0.9rem;
            backdrop-filter: blur(8px);
        }
        .surface {
            background: linear-gradient(180deg, rgba(15,23,42,0.88), rgba(30,41,59,0.86));
            border: 1px solid rgba(56,189,248,0.18);
            border-radius: 20px;
            padding: 1rem 1.1rem;
            box-shadow: 0 16px 36px rgba(2, 6, 23, 0.28);
            margin-bottom: 1rem;
            color: #ecf4ff;
        }
        .surface h2, .surface h3, .surface h4, .surface p, .surface li, .surface span, .surface label {
            color: #ecf4ff;
        }
        .surface [data-testid="stMarkdownContainer"] p {
            color: #dbeafe;
        }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0b1220 0%, #111b30 100%);
            border-right: 1px solid rgba(56,189,248,0.18);
        }
        section[data-testid="stSidebar"] * {
            color: #e5eefb;
        }
        div[data-testid="stMetric"] {
            background: linear-gradient(180deg, rgba(15,23,42,0.9), rgba(30,41,59,0.9));
            border: 1px solid rgba(56,189,248,0.18);
            padding: 0.7rem 0.75rem;
            border-radius: 14px;
            box-shadow: 0 12px 25px rgba(2, 6, 23, 0.22);
        }
        div[data-testid="stMetric"] label, div[data-testid="stMetric"] div {
            color: #ecf4ff !important;
        }
        .stButton > button {
            background: linear-gradient(135deg, #06b6d4 0%, #2563eb 55%, #7c3aed 100%);
            color: white;
            border: 0;
            border-radius: 999px;
            box-shadow: 0 10px 22px rgba(37,99,235,0.32);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 14px 28px rgba(37,99,235,0.4);
        }
        div[data-testid="stTabs"] button {
            font-weight: 700;
            color: #dbeafe;
        }
        div[data-testid="stTabs"] button[aria-selected="true"] {
            color: #ffffff;
            background: rgba(56,189,248,0.16);
            border-radius: 12px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def scheme_summary_row(row: dict) -> dict:
    return {
        "Scheme_Name": row.get("Scheme_Name", ""),
        "Category": row.get("Category", ""),
        "States": row.get("States", ""),
        "Eligibility": row.get("Eligibility", ""),
        "Benefits": row.get("Benefits", ""),
        "Application_Process": row.get("Application_Process", ""),
        "Official_Website": row.get("Official_Website", ""),
    }


st.markdown(
    """
    <div class="hero">
        <h1>🇮🇳 Government Schemes Chatbot</h1>
        <p>Discover schemes quickly, compare benefits, and explore everything in elegant tables.</p>
        <div class="chips">
            <span class="chip">🧠 NLP-powered</span>
            <span class="chip">📋 Table results</span>
            <span class="chip">⚡ Fast filtering</span>
            <span class="chip">🔎 Compare schemes</span>
            <span class="chip">🛠 Typo tolerant</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

available_datasets = ["data/schemes.csv"]
if Path("data/schemes_large.csv").exists():
    available_datasets.append("data/schemes_large.csv")

if "dataset_path" not in st.session_state:
    st.session_state.dataset_path = available_datasets[0]

with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    selected_dataset = st.selectbox(
        "Dataset",
        available_datasets,
        index=available_datasets.index(st.session_state.dataset_path),
        help="Choose the smaller dataset for speed or the large dataset for scale.",
    )
    if selected_dataset != st.session_state.dataset_path:
        st.session_state.dataset_path = selected_dataset
        st.session_state.pop("bot", None)
        st.session_state.pop("messages", None)
        st.rerun()

if "bot" not in st.session_state:
    st.session_state.bot = build_chatbot(st.session_state.dataset_path)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.markdown("### 📊 Dataset Overview")
    total_schemes = len(st.session_state.bot.df)
    categories = len({row.get("Category", "") for row in st.session_state.bot.df if row.get("Category")})
    states = len({row.get("States", "") for row in st.session_state.bot.df if row.get("States")})

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Schemes", f"{total_schemes:,}")
    with col2:
        st.metric("Categories", categories)
    with col3:
        st.metric("States", states)

    st.markdown("---")
    st.markdown("#### 💡 Quick prompts")
    for tip in [
        "Schemes for farmers in Maharashtra",
        "Top 5 health schemes",
        "PM Kisan vs Ayushman Bharat",
        "Women eligibility",
    ]:
        st.caption(f"• {tip}")


tab_search, tab_browse, tab_help = st.tabs(["🔍 Search", "📋 Browse", "❓ Help"])

with tab_search:
    st.markdown('<div class="surface">', unsafe_allow_html=True)
    st.subheader("Search Schemes")
    st.caption("Ask naturally; the answers return as structured tables.")

    example_cols = st.columns(4)
    quick_examples = [
        "Schemes for farmers",
        "Top 5 health schemes",
        "Women eligibility",
        "PM Kisan vs Ayushman Bharat",
    ]
    for column, example in zip(example_cols, quick_examples):
        with column:
            if st.button(example, use_container_width=True, key=f"quick_{example}"):
                st.session_state["prefill_query"] = example

    if st.session_state.get("prefill_query"):
        st.info(f"Suggested query: {st.session_state['prefill_query']}")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if isinstance(message["content"], str):
                st.markdown(message["content"])
            else:
                st.dataframe(message["content"], use_container_width=True, hide_index=True)

    user_input = st.chat_input("Ask about schemes...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        schemes_data, _intent = st.session_state.bot.get_schemes_as_dataframe(user_input)

        if schemes_data:
            df_show = pd.DataFrame([scheme_summary_row(row) for row in schemes_data])
            st.session_state.messages.append({"role": "assistant", "content": df_show})
        else:
            st.session_state.messages.append(
                {"role": "assistant", "content": st.session_state.bot.generate_response(user_input)}
            )
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

with tab_browse:
    st.markdown('<div class="surface">', unsafe_allow_html=True)
    st.subheader("Browse All Schemes")
    st.caption("Filter the database and inspect the table directly.")

    col_a, col_b, col_c = st.columns(3)
    categories_list = ["All"] + sorted(
        {row.get("Category", "") for row in st.session_state.bot.df if row.get("Category")}
    )
    states_list = ["All"] + sorted(
        {row.get("States", "") for row in st.session_state.bot.df if row.get("States")}
    )

    with col_a:
        selected_category = st.selectbox("Category", categories_list, key="cat_filter")
    with col_b:
        selected_state = st.selectbox("State", states_list, key="state_filter")
    with col_c:
        search_text = st.text_input("Search by scheme name", key="search_filter")

    filtered = st.session_state.bot.df
    if selected_category != "All":
        filtered = [row for row in filtered if row.get("Category") == selected_category]
    if selected_state != "All":
        filtered = [row for row in filtered if selected_state in row.get("States", "All")]
    if search_text:
        filtered = [row for row in filtered if search_text.lower() in row.get("Scheme_Name", "").lower()]

    if filtered:
        df_filtered = pd.DataFrame([scheme_summary_row(row) for row in filtered])
        st.dataframe(df_filtered, use_container_width=True, height=470, hide_index=True)
        st.caption(f"Showing {len(filtered)} scheme(s)")
    else:
        st.info("No schemes found with the selected filters.")
    st.markdown("</div>", unsafe_allow_html=True)

with tab_help:
    st.markdown('<div class="surface">', unsafe_allow_html=True)
    st.subheader("How to Use")
    left, right = st.columns(2)

    with left:
        st.markdown(
            """
            #### Search examples
            - Schemes for farmers
            - Health schemes in Maharashtra
            - Women schemes

            #### Compare
            - PM Kisan vs Ayushman Bharat

            #### Top results
            - Top 5 health schemes
            """
        )

    with right:
        st.markdown(
            """
            #### Eligibility
            - Women eligibility
            - Student schemes

            #### Browse features
            - Use dropdown filters
            - Search by name
            - See all details in tables

            #### Typo handling
            - Auto-corrects simple typos
            - Understands synonyms
            """
        )

    st.markdown("---")
    st.markdown(
        """
        #### Available fields
        - Scheme_Name
        - Category
        - States
        - Eligibility
        - Benefits
        - Application_Process
        - Official_Website
        - Description
        """
    )
    st.markdown("</div>", unsafe_allow_html=True)
