
import sys
import logging
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# Project configuration
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.build_vector_db import build_db
from src.rag_engine import answer_question

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="FIFA World Cup RAG Assistant",
    page_icon="🏆",
    layout="wide"
)

# --------------------------------------------------
# Application header
# --------------------------------------------------

st.title("🏆 FIFA World Cup RAG Assistant: 1930–2026")

st.caption(
    "Ask questions, compare tournaments, and explore "
    "winners, best players, goalkeepers and top scorers."
)

# --------------------------------------------------
# Dataset loading
# --------------------------------------------------

DATA_PATH = ROOT_DIR / "data" / "worldcup_summary.csv"


@st.cache_data
def load_data(path):
    data = pd.read_csv(path)

    data["year"] = pd.to_numeric(
        data["year"], errors="coerce"
    )

    data = data.dropna(subset=["year"])
    data["year"] = data["year"].astype(int)

    data["top_scorer_goals"] = pd.to_numeric(
        data["top_scorer_goals"],
        errors="coerce"
    )

    return data.sort_values("year")


try:
    df = load_data(DATA_PATH)

except Exception:
    logger.exception("Dataset loading failed")
    st.error("Unable to load the World Cup dataset.")
    st.stop()

if df.empty:
    st.warning("The World Cup dataset is empty.")
    st.stop()

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.header("⚙️ Configuration")

    if st.button("Build / Refresh Vector DB"):

        with st.spinner("Building vector database..."):

            try:
                build_db()
                st.success("Vector database updated.")

            except Exception:
                logger.exception("Vector database build failed")
                st.error("Unable to build the vector database.")

    st.divider()

    st.header("🔎 Filters")

    available_years = sorted(
        df["year"].unique().tolist()
    )

    default_years = [
        year for year in [2018, 2022, 2026]
        if year in available_years
    ]

    years = st.multiselect(
        "Select years to compare",
        options=available_years,
        default=default_years
    )

    st.divider()

    st.caption("FIFA World Cup Intelligence Assistant")
    st.caption("Version 2.0.1")

# --------------------------------------------------
# Tournament statistics
# --------------------------------------------------

st.subheader("📊 World Cup Overview")

valid_winners = df["winner"].dropna().astype(str).str.strip()

valid_winners = valid_winners[
    ~valid_winners.str.lower().isin([
        "", "tbd", "unknown", "pending",
        "not decided", "nan", "n/a"
    ])
]

valid_winners = valid_winners.replace({
    "West Germany": "Germany"
})

counts = (
    valid_winners
    .value_counts()
    .rename_axis("Country")
    .reset_index(name="Titles")
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Editions in Dataset",
    df["year"].nunique()
)

col2.metric(
    "First World Cup",
    int(df["year"].min())
)

col3.metric(
    "Latest Edition in Dataset",
    int(df["year"].max())
)

col4.metric(
    "Winning Countries",
    len(counts)
)

st.caption(
    "The official goalkeeper award began in 1994. "
    "Early player award estimates may be unverified."
)

# --------------------------------------------------
# World Cup titles chart
# --------------------------------------------------

st.subheader("🏆 Titles by Country")

if not counts.empty:

    fig_titles = px.bar(
        counts,
        x="Country",
        y="Titles",
        color="Country",
        text="Titles",
        title="FIFA World Cup Titles by Country",
        template="plotly_white"
    )

    fig_titles.update_traces(
        textposition="outside"
    )

    fig_titles.update_layout(
        showlegend=False,
        xaxis_title="Country",
        yaxis_title="World Cup Titles",
        height=450
    )

    st.plotly_chart(
        fig_titles,
        use_container_width=True
    )

else:
    st.warning("No winner information is available.")

# --------------------------------------------------
# Complete dataset
# --------------------------------------------------

st.subheader("📚 World Cup Dataset")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    label="Download World Cup Dataset",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="fifa_world_cup_dataset.csv",
    mime="text/csv"
)

# --------------------------------------------------
# Tournament comparison
# --------------------------------------------------

st.subheader("⚽ Compare World Cups")

compare_df = (
    df[df["year"].isin(years)]
    if years
    else df.tail(5)
)

comparison_columns = [
    "year",
    "host",
    "winner",
    "runner_up",
    "best_player",
    "best_goalkeeper",
    "top_scorer",
    "top_scorer_goals",
    "player_award_status",
    "goalkeeper_award_status"
]

available_columns = [
    column for column in comparison_columns
    if column in compare_df.columns
]

st.dataframe(
    compare_df[available_columns],
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# Top scorer chart
# --------------------------------------------------

chart_df = compare_df.dropna(
    subset=["top_scorer_goals"]
).copy()

if not chart_df.empty:

    chart_df["year"] = chart_df["year"].astype(str)

    fig_scorers = px.bar(
        chart_df,
        x="year",
        y="top_scorer_goals",
        color="winner",
        text="top_scorer_goals",
        title="Top Scorer Goals by Selected Tournament",
        template="plotly_white"
    )

    fig_scorers.update_traces(
        textposition="outside"
    )

    fig_scorers.update_layout(
        xaxis_title="World Cup Year",
        yaxis_title="Goals Scored",
        height=450
    )

    st.plotly_chart(
        fig_scorers,
        use_container_width=True
    )

else:
    st.info("No top scorer data is available for these years.")

# --------------------------------------------------
# RAG Assistant
# --------------------------------------------------

st.divider()

st.subheader("🤖 Ask the RAG Assistant")

query = st.text_input(
    "Enter your World Cup question",
    placeholder="Compare the 1986 and 2022 World Cups"
)

if st.button("Ask Assistant", type="primary"):

    if not query.strip():

        st.warning("Please enter a question.")

    else:

        with st.spinner(
            "Retrieving documents and generating answer..."
        ):

            try:

                response = answer_question(
                    query.strip(),
                    k=6
                )

                st.markdown("### AI Generated Answer")
                st.write(response)

            except Exception:

                logger.exception("RAG question answering failed")

                st.error(
                    "Unable to generate an answer. "
                    "Check your API configuration and "
                    "vector database."
                )

# --------------------------------------------------
# Project budget
# --------------------------------------------------

st.divider()

st.subheader("💷 Approximate Project Budget")

budget = pd.DataFrame(
    [
        [
            "Data collection and cleaning",
            "1–2 days",
            "£150–£400"
        ],
        [
            "RAG pipeline and vector database",
            "2–3 days",
            "£400–£800"
        ],
        [
            "Streamlit dashboard",
            "2 days",
            "£300–£600"
        ],
        [
            "LLM integration and testing",
            "1–2 days",
            "£200–£500"
        ],
        [
            "Deployment and documentation",
            "1 day",
            "£150–£300"
        ]
    ],
    columns=[
        "Task",
        "Time",
        "Approximate Cost"
    ]
)

st.table(budget)

st.info(
    "Estimated student/portfolio budget: £0–£100 "
    "using free or local tools. "
    "Estimated freelance production budget: "
    "£1,200–£2,600."
)

# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "Developed by Mohammad Jasim Uddin | "
    "FIFA World Cup Intelligence Assistant | "
    "Version 2.0.1"
)
