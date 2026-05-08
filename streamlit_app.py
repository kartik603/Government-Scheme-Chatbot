from pathlib import Path

import pandas as pd
import streamlit as st

from chatbot import build_chatbot


DATASET_OPTIONS = ["data/schemes.csv", "data/schemes_large.csv"]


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
        .chip-row {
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


def row_value(row: dict, *keys: str) -> str:
    for key in keys:
        value = row.get(key, "")
        if value:
            return str(value)
    return ""


def summary_row(row: dict) -> dict:
    return {
        "Scheme_Name": row_value(row, "Scheme_Name"),
        "Category": row_value(row, "Category"),
        "State": row_value(row, "State", "States"),
        "Eligibility": row_value(row, "Eligibility"),
        "Benefits": row_value(row, "Benefits", "Description"),
        "Application_Process": row_value(row, "Application_Process"),
        "Official_Website": row_value(row, "Official_Website"),
    }


def normalized_rows(rows: list[dict]) -> list[dict]:
    return [summary_row(row) for row in rows]


def load_bot(dataset_path: str):
    if st.session_state.get("dataset_path") != dataset_path or "bot" not in st.session_state:
        st.session_state.dataset_path = dataset_path
        st.session_state.bot = build_chatbot(dataset_path)
        st.session_state.chat_log = []
    return st.session_state.bot


def safe_search_response(bot, user_input: str):
    result = bot.get_schemes_as_dataframe(user_input)
    if isinstance(result, tuple):
        schemes, _intent = result
        if schemes:
            return pd.DataFrame(normalized_rows(schemes))
        return bot.generate_response(user_input)
    return result


def render_chat_history():
    for message in st.session_state.get("chat_log", []):
        with st.chat_message(message["role"]):
            content = message["content"]
            if isinstance(content, pd.DataFrame):
                st.dataframe(content, use_container_width=True, hide_index=True)
            else:
                st.markdown(content)


st.markdown(
    """
    <div class="hero">
        <h1>🇮🇳 Government Schemes Chatbot</h1>
        <p>Discover schemes quickly, compare benefits, and explore everything in elegant tables.</p>
        <div class="chip-row">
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

available_datasets = [path for path in DATASET_OPTIONS if Path(path).exists()]
if not available_datasets:
    st.error("No dataset files were found in the data/ folder.")
    st.stop()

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

    bot = load_bot(selected_dataset)

    st.markdown("### 📊 Dataset Overview")
    total_schemes = len(bot.df)
    categories = len({row_value(row, "Category") for row in bot.df if row_value(row, "Category")})
    states = len({row_value(row, "State", "States") for row in bot.df if row_value(row, "State", "States")})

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


bot = load_bot(st.session_state.dataset_path)
if "chat_log" not in st.session_state:
    st.session_state.chat_log = []


tab_search, tab_browse, tab_help = st.tabs(["🔍 Search", "📋 Browse", "❓ Help"])

with tab_search:
    st.markdown('<div class="surface">', unsafe_allow_html=True)
    st.subheader("Search Schemes")
    st.caption("Ask naturally; the answers return as structured tables when possible.")

    quick_cols = st.columns(4)
    quick_examples = [
        "Schemes for farmers",
        "Top 5 health schemes",
        "Women eligibility",
        "PM Kisan vs Ayushman Bharat",
    ]

    for column, example in zip(quick_cols, quick_examples):
        with column:
            if st.button(example, use_container_width=True, key=f"quick_{example}"):
                st.session_state.search_query = example

    query = st.text_input(
        "Ask about schemes...",
        value=st.session_state.get("search_query", ""),
        placeholder="e.g. Schemes for farmers in Maharashtra",
        key="search_query",
    )

    if st.button("Search", type="primary", use_container_width=True):
        if query.strip():
            st.session_state.chat_log.append({"role": "user", "content": query.strip()})
            response = safe_search_response(bot, query.strip())
            st.session_state.chat_log.append({"role": "assistant", "content": response})
        else:
            st.warning("Please enter a scheme-related query.")

    render_chat_history()
    st.markdown("</div>", unsafe_allow_html=True)

with tab_browse:
    st.markdown('<div class="surface">', unsafe_allow_html=True)
    st.subheader("Browse All Schemes")
    st.caption("Filter the database and inspect the table directly.")

    col_a, col_b, col_c = st.columns(3)
    categories_list = ["All"] + sorted({row_value(row, "Category") for row in bot.df if row_value(row, "Category")})
    states_list = ["All"] + sorted({row_value(row, "State", "States") for row in bot.df if row_value(row, "State", "States")})

    with col_a:
        selected_category = st.selectbox("Category", categories_list, key="cat_filter")
    with col_b:
        selected_state = st.selectbox("State", states_list, key="state_filter")
    with col_c:
        search_text = st.text_input("Search by scheme name", key="search_filter")

    filtered = bot.df
    if selected_category != "All":
        filtered = [row for row in filtered if row_value(row, "Category") == selected_category]
    if selected_state != "All":
        filtered = [row for row in filtered if selected_state in row_value(row, "State", "States")]
    if search_text:
        filtered = [row for row in filtered if search_text.lower() in row_value(row, "Scheme_Name").lower()]

    if filtered:
        st.dataframe(pd.DataFrame(normalized_rows(filtered)), use_container_width=True, height=470, hide_index=True)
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
        - State
        - Eligibility
        - Benefits
        - Application_Process
        - Official_Website
        - Description
        """
    )
    st.markdown("</div>", unsafe_allow_html=True)
