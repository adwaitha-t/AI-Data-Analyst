import tempfile
import csv
import os
import json
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.duckdb import DuckDbTools
from agno.tools.pandas import PandasTools

# ================= UI CONFIG =================
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {
    --bg:        #f0f4f8;
    --surface:   #ffffff;
    --surface2:  #f8fafc;
    --border:    #dde3ed;
    --border2:   #c8d3e8;
    --blue:      #1a56db;
    --blue-mid:  #2563eb;
    --blue-lt:   #eff4ff;
    --blue-glow: rgba(26,86,219,0.12);
    --navy:      #0f2d6b;
    --accent:    #0ea5e9;
    --green:     #059669;
    --warn:      #d97706;
    --danger:    #dc2626;
    --text:      #0f172a;
    --sub:       #334155;
    --muted:     #64748b;
    --muted2:    #94a3b8;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2.5rem 3rem 2.5rem !important; max-width: 1400px !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--navy) !important;
    border-right: none !important;
    box-shadow: 4px 0 24px rgba(15,45,107,0.15) !important;
}
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
section[data-testid="stSidebar"] .stTextInput > div > input {
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.18) !important;
    color: #fff !important;
    border-radius: 8px !important;
    font-family: 'IBM Plex Mono', monospace !important;
}
section[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.18) !important;
    color: #fff !important;
    border-radius: 8px !important;
}
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.12) !important; }
section[data-testid="stSidebar"] .stSuccess {
    background: rgba(5,150,105,0.2) !important;
    border: 1px solid rgba(5,150,105,0.4) !important;
    border-radius: 8px !important;
}
section[data-testid="stSidebar"] .stInfo {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 8px !important;
}

/* ── Hero ── */
.hero {
    background: linear-gradient(120deg, var(--navy) 0%, #1e40af 55%, #1d4ed8 100%);
    border-radius: 20px;
    padding: 2.8rem 3.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 40px rgba(15,45,107,0.25);
}
.hero::before {
    content: '';
    position: absolute; top: -80px; right: -80px;
    width: 280px; height: 280px;
    background: radial-gradient(circle, rgba(255,255,255,0.06) 0%, transparent 70%);
    border-radius: 50%;
}
.hero::after {
    content: '';
    position: absolute; bottom: -60px; left: 40%;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(14,165,233,0.12) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-badge {
    display: inline-flex; align-items: center; gap: 0.4rem;
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.22);
    color: #bfdbfe;
    font-size: 0.72rem; font-family: 'IBM Plex Mono', monospace;
    letter-spacing: 0.1em; text-transform: uppercase;
    padding: 0.3rem 0.9rem; border-radius: 20px; margin-bottom: 1.2rem;
}
.hero-title {
    font-size: 2.4rem; font-weight: 700; color: #ffffff;
    margin: 0 0 0.6rem 0; line-height: 1.15; letter-spacing: -0.02em;
}
.hero-title span { color: #93c5fd; }
.hero-sub {
    font-size: 0.98rem; color: #93c5fd;
    font-weight: 400; margin: 0;
}

/* ── Metric cards ── */
.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.4rem 1.2rem;
    text-align: center;
    box-shadow: 0 1px 6px rgba(15,45,107,0.06);
    transition: all 0.2s ease;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--blue), var(--accent));
}
.metric-card:hover {
    border-color: var(--border2);
    box-shadow: 0 6px 20px rgba(26,86,219,0.1);
    transform: translateY(-2px);
}
.metric-value {
    font-size: 1.9rem; font-weight: 700; color: var(--navy);
    font-family: 'IBM Plex Mono', monospace; letter-spacing: -0.02em;
}
.metric-label {
    font-size: 0.72rem; color: var(--muted); margin-top: 0.3rem;
    text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600;
}

/* ── Section headers ── */
.section-header {
    font-size: 0.75rem; font-weight: 700; color: var(--muted);
    text-transform: uppercase; letter-spacing: 0.12em;
    margin: 1.8rem 0 0.9rem; padding-bottom: 0.6rem;
    border-bottom: 1px solid var(--border);
    display: flex; align-items: center; gap: 0.5rem;
}

/* ── Inputs ── */
.stTextArea textarea {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.88rem !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04) !important;
}
.stTextArea textarea:focus {
    border-color: var(--blue-mid) !important;
    box-shadow: 0 0 0 3px var(--blue-glow) !important;
}
.stTextInput > div > input {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'IBM Plex Mono', monospace !important;
}
.stTextInput > div > input:focus {
    border-color: var(--blue-mid) !important;
    box-shadow: 0 0 0 3px var(--blue-glow) !important;
}
.stSelectbox > div > div {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--blue) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 9px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    height: 44px !important;
    letter-spacing: 0.01em !important;
    transition: all 0.18s ease !important;
    box-shadow: 0 2px 8px rgba(26,86,219,0.2) !important;
}
.stButton > button:hover {
    background: #1648c0 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(26,86,219,0.3) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ── File uploader ── */
.stFileUploader > div {
    background: var(--surface) !important;
    border: 2px dashed var(--border2) !important;
    border-radius: 14px !important;
    padding: 1rem !important;
    transition: border-color 0.2s !important;
}
.stFileUploader > div:hover {
    border-color: var(--blue-mid) !important;
    background: var(--blue-lt) !important;
}

/* ── Result box ── */
.result-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--blue);
    border-radius: 12px;
    padding: 1.5rem 1.75rem;
    margin-top: 0.75rem;
    font-size: 0.93rem;
    line-height: 1.75;
    color: var(--sub);
    box-shadow: 0 2px 8px rgba(15,45,107,0.06);
}

/* ── Query bubble ── */
.query-bubble {
    background: var(--blue-lt);
    border: 1px solid #c7d7f9;
    border-radius: 10px;
    padding: 0.7rem 1rem;
    margin-bottom: 0.4rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.83rem;
    color: var(--blue);
    font-weight: 500;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px 10px 0 0 !important;
    padding: 0 0.5rem !important;
    gap: 0.25rem !important;
}
.stTabs [data-baseweb="tab"] {
    color: var(--muted) !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: 0.75rem 1.2rem !important;
    border-radius: 8px 8px 0 0 !important;
}
.stTabs [aria-selected="true"] {
    color: var(--blue) !important;
    background: var(--blue-lt) !important;
    border-bottom: 2px solid var(--blue) !important;
}

/* ── Dataframe ── */
.stDataFrame {
    border-radius: 12px !important;
    overflow: hidden !important;
    border: 1px solid var(--border) !important;
    box-shadow: 0 1px 6px rgba(15,45,107,0.06) !important;
}

/* ── Alerts ── */
.stInfo {
    background: var(--blue-lt) !important;
    border: 1px solid #c7d7f9 !important;
    color: var(--navy) !important;
    border-radius: 10px !important;
}
.stWarning {
    background: #fffbeb !important;
    border: 1px solid #fde68a !important;
    border-radius: 10px !important;
}
.stError {
    background: #fef2f2 !important;
    border: 1px solid #fecaca !important;
    border-radius: 10px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: var(--blue); }
</style>
""", unsafe_allow_html=True)

# ================= SESSION STATE =================
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "agent" not in st.session_state:
    st.session_state.agent = None
if "df" not in st.session_state:
    st.session_state.df = None
if "temp_path" not in st.session_state:
    st.session_state.temp_path = None

# ================= HERO =================
st.markdown("""
<div class="hero">
    <div class="hero-badge">✦ AI-POWERED · NATURAL LANGUAGE · INSTANT INSIGHTS</div>
    <div class="hero-title">📊 AI <span>Data Analyst</span></div>
    <div class="hero-sub">Upload any dataset → Ask in plain English → Get instant SQL-powered insights</div>
</div>
""", unsafe_allow_html=True)

# ================= SIDEBAR =================
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")

    openai_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    if openai_key:
        st.session_state.openai_key = openai_key
        st.success("✅ API key saved")
    else:
        st.info("🔑 Enter your OpenAI API key to begin")

    st.markdown("---")
    model_choice = st.selectbox(
        "🧠 Model",
        ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"],
        index=0,
        help="gpt-4o is recommended for best accuracy"
    )

    st.markdown("---")
    st.markdown("### 📝 Query History")
    if st.session_state.chat_history:
        for i, h in enumerate(reversed(st.session_state.chat_history[-5:])):
            st.markdown(f"<div style='font-size:0.75rem;color:#93c5fd;padding:0.3rem 0;border-bottom:1px solid rgba(255,255,255,0.1)'>{'🔍 ' + h['query'][:45] + '…' if len(h['query']) > 45 else '🔍 ' + h['query']}</div>", unsafe_allow_html=True)
        if st.button("🗑 Clear History"):
            st.session_state.chat_history = []
            st.rerun()
    else:
        st.markdown("<div style='color:#93c5fd;font-size:0.8rem'>No queries yet</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("<div style='color:#64748b;font-size:0.75rem'>Built by <b style='color:#818cf8'>Vaishnavi Shinde</b><br>AI/ML Enthusiast · LLM & Agents</div>", unsafe_allow_html=True)


# ================= HELPERS =================

def smart_type_infer(df: pd.DataFrame) -> pd.DataFrame:
    """Robust column-type inference for any dataset."""
    for col in df.columns:
        if df[col].dtype == object:
            # Try datetime
            if any(k in col.lower() for k in ["date", "time", "dt", "year", "month"]):
                try:
                    df[col] = pd.to_datetime(df[col], infer_datetime_format=True, errors="coerce")
                    continue
                except Exception:
                    pass
            # Try numeric
            try:
                converted = pd.to_numeric(df[col], errors="coerce")
                if converted.notna().sum() / max(len(df), 1) > 0.6:
                    df[col] = converted
                    continue
            except Exception:
                pass
    return df


def preprocess_and_save(file) -> tuple:
    """Load, clean, type-infer, and persist uploaded file to a temp CSV."""
    try:
        if file.name.endswith(".csv"):
            # Try multiple encodings
            for enc in ["utf-8", "latin-1", "cp1252"]:
                try:
                    df = pd.read_csv(file, encoding=enc, na_values=["NA", "N/A", "missing", "null", "NULL", "None", ""])
                    break
                except UnicodeDecodeError:
                    file.seek(0)
            else:
                st.error("Could not decode the CSV file.")
                return None, None, None
        elif file.name.endswith(".xlsx"):
            df = pd.read_excel(file, na_values=["NA", "N/A", "missing", "null", "NULL", "None", ""])
        else:
            st.error("Unsupported format. Please upload CSV or XLSX.")
            return None, None, None

        # Strip whitespace from column names
        df.columns = [str(c).strip().replace(" ", "_").replace("/", "_").replace("-", "_") for c in df.columns]

        # Drop fully empty rows / columns
        df.dropna(how="all", inplace=True)
        df.dropna(axis=1, how="all", inplace=True)

        # Smart type inference
        df = smart_type_infer(df)

        # Save to temp CSV
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="w", newline="") as f:
            temp_path = f.name
            df.to_csv(temp_path, index=False, quoting=csv.QUOTE_NONNUMERIC)

        return temp_path, df.columns.tolist(), df

    except Exception as e:
        st.error(f"❌ Error processing file: {e}")
        return None, None, None


def build_agent(model_id: str, api_key: str, temp_path: str) -> Agent:
    """Construct and return a fresh Agno agent with DuckDB + Pandas tools."""
    duckdb_tools = DuckDbTools()
    duckdb_tools.load_local_csv_to_table(path=temp_path, table="uploaded_data")

    agent = Agent(
        model=OpenAIChat(id=model_id, api_key=api_key),
        tools=[duckdb_tools, PandasTools()],
        system_message="""
You are an expert data analyst with deep SQL and statistics knowledge.

RULES:
1. The dataset is in DuckDB table named **uploaded_data**.
2. Always write and run SQL using DuckDB tools to answer the question accurately.
3. Format numbers nicely (e.g., commas, 2 decimal places where relevant).
4. Structure your response:
   - **SQL Used** (in a code block)
   - **Result** (table or values)
   - **Insight** (plain English interpretation, 1-3 sentences)
5. If the query is ambiguous, make a reasonable assumption and state it.
6. Handle NULLs gracefully in SQL (use COALESCE or IS NOT NULL filters when needed).
7. Avoid full table scans for preview-style queries; use LIMIT.
""",
        markdown=True,
    )
    return agent


def generate_auto_charts(df: pd.DataFrame):
    """Auto-generate relevant charts based on column types."""
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    date_cols = df.select_dtypes(include=["datetime64"]).columns.tolist()

    charts = []

    # Numeric distribution
    if num_cols:
        for col in num_cols[:3]:
            fig = px.histogram(
                df, x=col, nbins=30,
                title=f"Distribution of {col}",
                color_discrete_sequence=["#1a56db"],
                template="plotly_white"
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#0f172a", title_font_size=13,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            charts.append(("histogram", col, fig))

    # Categorical bar
    if cat_cols and num_cols:
        cat_col = cat_cols[0]
        num_col = num_cols[0]
        top = df.groupby(cat_col)[num_col].sum().nlargest(10).reset_index()
        fig = px.bar(
            top, x=cat_col, y=num_col,
            title=f"Top {cat_col} by {num_col}",
            color=num_col, color_continuous_scale="Blues",
            template="plotly_white"
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#0f172a", title_font_size=13,
            margin=dict(l=20, r=20, t=40, b=20), showlegend=False
        )
        charts.append(("bar", f"{cat_col} vs {num_col}", fig))

    # Time series
    if date_cols and num_cols:
        date_col = date_cols[0]
        num_col = num_cols[0]
        ts = df.groupby(date_col)[num_col].sum().reset_index()
        fig = px.line(
            ts, x=date_col, y=num_col,
            title=f"{num_col} over time",
            color_discrete_sequence=["#0ea5e9"],
            template="plotly_white"
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#0f172a", title_font_size=13,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        charts.append(("line", f"{date_col} trend", fig))

    # Correlation heatmap
    if len(num_cols) >= 3:
        corr = df[num_cols[:8]].corr()
        fig = px.imshow(
            corr, text_auto=".2f",
            title="Correlation Matrix",
            color_continuous_scale="RdBu_r",
            template="plotly_white"
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#0f172a", title_font_size=13,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        charts.append(("heatmap", "Correlations", fig))

    # Pie for low-cardinality cat
    if cat_cols:
        for col in cat_cols:
            if 2 <= df[col].nunique() <= 8:
                counts = df[col].value_counts()
                fig = px.pie(
                    values=counts.values, names=counts.index,
                    title=f"{col} Breakdown",
                    color_discrete_sequence=px.colors.qualitative.Bold,
                    template="plotly_white"
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#0f172a", title_font_size=13,
                    margin=dict(l=20, r=20, t=40, b=20)
                )
                charts.append(("pie", col, fig))
                break

    return charts


def data_quality_report(df: pd.DataFrame) -> dict:
    report = {}
    for col in df.columns:
        null_pct = df[col].isnull().mean() * 100
        unique = df[col].nunique()
        dtype = str(df[col].dtype)
        report[col] = {
            "dtype": dtype,
            "null_pct": round(null_pct, 1),
            "unique": unique,
            "sample": str(df[col].dropna().iloc[0]) if not df[col].dropna().empty else "—"
        }
    return report


# ================= FILE UPLOAD =================
st.markdown('<div class="section-header">📂 Upload Dataset</div>', unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Drop your CSV or Excel file here",
    type=["csv", "xlsx"],
    label_visibility="collapsed"
)

# ================= MAIN LOGIC =================
if uploaded_file is not None and "openai_key" in st.session_state:

    # Process only when file changes
    file_key = uploaded_file.name + str(uploaded_file.size)
    if st.session_state.get("_file_key") != file_key:
        with st.spinner("Processing dataset…"):
            temp_path, columns, df = preprocess_and_save(uploaded_file)
        if temp_path and df is not None:
            st.session_state.temp_path = temp_path
            st.session_state.df = df
            st.session_state.agent = build_agent(model_choice, st.session_state.openai_key, temp_path)
            st.session_state._file_key = file_key
            st.session_state.chat_history = []

    df = st.session_state.df

    if df is not None:
        # ─── Metrics ────────────────────────────────────────────────────────
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
        date_cols = df.select_dtypes(include=["datetime64"]).columns.tolist()
        missing_pct = round(df.isnull().mean().mean() * 100, 1)

        mc1, mc2, mc3, mc4, mc5 = st.columns(5)
        for col_ui, val, label in [
            (mc1, f"{len(df):,}", "Rows"),
            (mc2, str(len(df.columns)), "Columns"),
            (mc3, str(len(num_cols)), "Numeric"),
            (mc4, str(len(cat_cols)), "Categorical"),
            (mc5, f"{missing_pct}%", "Missing"),
        ]:
            col_ui.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{val}</div>
                <div class="metric-label">{label}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("")

        # ─── Tabs ───────────────────────────────────────────────────────────
        tab1, tab2, tab3, tab4 = st.tabs(["🔍 Preview", "📈 Auto Charts", "🧪 Data Quality", "🤖 AI Analysis"])

        # ─── Tab 1: Preview ─────────────────────────────────────────────────
        with tab1:
            st.markdown('<div class="section-header">Dataset Preview</div>', unsafe_allow_html=True)
            n_rows = st.slider("Rows to display", 5, min(200, len(df)), 20, key="preview_rows")
            st.dataframe(df.head(n_rows), use_container_width=True, height=380)

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**📋 Column Types**")
                dtype_df = pd.DataFrame({
                    "Column": df.columns,
                    "Type": [str(df[c].dtype) for c in df.columns],
                    "Non-Null": [df[c].notna().sum() for c in df.columns]
                })
                st.dataframe(dtype_df, use_container_width=True, hide_index=True)
            with c2:
                st.markdown("**📊 Numeric Summary**")
                if num_cols:
                    st.dataframe(df[num_cols].describe().round(2), use_container_width=True)
                else:
                    st.info("No numeric columns detected.")

        # ─── Tab 2: Auto Charts ──────────────────────────────────────────────
        with tab2:
            st.markdown('<div class="section-header">Auto-Generated Visualizations</div>', unsafe_allow_html=True)
            charts = generate_auto_charts(df)
            if charts:
                # Display charts in 2-column grid
                pairs = [charts[i:i+2] for i in range(0, len(charts), 2)]
                for pair in pairs:
                    cols = st.columns(len(pair))
                    for col_ui, (kind, name, fig) in zip(cols, pair):
                        with col_ui:
                            st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Upload a richer dataset to see auto-generated charts.")

            # Custom chart builder
            st.markdown('<div class="section-header">🔧 Custom Chart Builder</div>', unsafe_allow_html=True)
            cb1, cb2, cb3 = st.columns(3)
            with cb1:
                chart_type = st.selectbox("Chart type", ["Bar", "Line", "Scatter", "Histogram", "Box", "Pie"])
            with cb2:
                x_col = st.selectbox("X axis", df.columns.tolist(), key="cx")
            with cb3:
                y_col = st.selectbox("Y axis", [None] + df.columns.tolist(), key="cy")

            if st.button("📊 Generate Chart"):
                try:
                    kwargs = dict(data_frame=df, x=x_col, template="plotly_white",
                                  color_discrete_sequence=["#1a56db"])
                    if y_col:
                        kwargs["y"] = y_col
                    fn_map = {
                        "Bar": px.bar, "Line": px.line, "Scatter": px.scatter,
                        "Histogram": px.histogram, "Box": px.box, "Pie": px.pie
                    }
                    if chart_type == "Pie":
                        kwargs = dict(data_frame=df, names=x_col,
                                      values=y_col if y_col else None,
                                      template="plotly_white",
                                      color_discrete_sequence=px.colors.qualitative.Bold)
                    fig = fn_map[chart_type](**kwargs)
                    fig.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        font_color="#0f172a", margin=dict(l=20, r=20, t=40, b=20)
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Chart error: {e}")

        # ─── Tab 3: Data Quality ─────────────────────────────────────────────
        with tab3:
            st.markdown('<div class="section-header">Column-Level Quality Report</div>', unsafe_allow_html=True)
            quality = data_quality_report(df)
            rows = []
            for col, info in quality.items():
                miss = info["null_pct"]
                status = "🟢" if miss == 0 else ("🟡" if miss < 20 else "🔴")
                rows.append({
                    "Column": col,
                    "Type": info["dtype"],
                    "Missing %": f"{miss}%",
                    "Unique Values": info["unique"],
                    "Sample": info["sample"],
                    "Status": status,
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

            # Missingness heatmap
            if df.isnull().any().any():
                st.markdown("**Missing Values Heatmap**")
                miss_df = df.isnull().astype(int)
                fig = px.imshow(
                    miss_df.T, title="Missing Value Map (yellow = missing)",
                    color_continuous_scale=[[0, "#f0f4f8"], [1, "#ff6b6b"]],
                    template="plotly_white", aspect="auto"
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#0f172a", margin=dict(l=20, r=20, t=40, b=20)
                )
                st.plotly_chart(fig, use_container_width=True)

        # ─── Tab 4: AI Analysis ──────────────────────────────────────────────
        with tab4:
            st.markdown('<div class="section-header">Natural Language Query Engine</div>', unsafe_allow_html=True)

            # Example chips (displayed as text, clickable via button)
            example_queries = [
                "What are the top 5 rows by highest value?",
                "Show average of all numeric columns",
                "Count of rows per category",
                "What percentage of values are missing per column?",
                "Show the distribution summary of numeric columns",
                "Which column has the most unique values?",
            ]

            st.markdown("**💡 Example queries — click to use:**")
            eq_cols = st.columns(3)
            for i, q in enumerate(example_queries):
                with eq_cols[i % 3]:
                    if st.button(q, key=f"eq_{i}", use_container_width=True):
                        st.session_state["_prefill_query"] = q

            st.markdown("")

            prefill = st.session_state.pop("_prefill_query", "")
            user_query = st.text_area(
                "Ask a question about your data",
                value=prefill,
                placeholder="e.g. What is the average revenue by region?",
                height=100,
                key="user_query_input"
            )

            run_col, clear_col = st.columns([3, 1])
            with run_col:
                run_query = st.button("🚀 Run Analysis", use_container_width=True)
            with clear_col:
                if st.button("🗑 Clear", use_container_width=True):
                    st.session_state.chat_history = []
                    st.rerun()

            # Run the agent
            if run_query:
                if not user_query.strip():
                    st.warning("Please enter a question.")
                elif st.session_state.agent is None:
                    st.error("Agent not initialized. Please re-upload your file.")
                else:
                    with st.spinner("🤖 Analyzing…"):
                        try:
                            response = st.session_state.agent.run(user_query)
                            result = response.content if hasattr(response, "content") else str(response)
                        except Exception as e:
                            result = f"❌ Agent error: {e}"

                    st.session_state.chat_history.append({
                        "query": user_query,
                        "result": result
                    })

            # Display conversation history
            for entry in reversed(st.session_state.chat_history):
                st.markdown(f"""
                <div style='background:#eff4ff;border:1px solid #c7d7f9;border-radius:10px;
                            padding:0.75rem 1rem;margin-bottom:0.5rem;
                            font-family:"IBM Plex Mono",monospace;font-size:0.85rem;color:#1a56db;font-weight:500'>
                    🔍 {entry["query"]}
                </div>""", unsafe_allow_html=True)
                st.markdown(f'<div class="result-box">{entry["result"]}</div>', unsafe_allow_html=True)
                st.markdown("")

elif uploaded_file is None and "openai_key" not in st.session_state:
    st.info("👈 Enter your OpenAI API key in the sidebar, then upload a dataset to get started.")
elif uploaded_file is None:
    st.info("📂 Upload a CSV or Excel file to begin analysis.")
elif "openai_key" not in st.session_state:
    st.warning("🔑 Please enter your OpenAI API key in the sidebar.")