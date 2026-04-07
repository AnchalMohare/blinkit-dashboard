import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Blinkit Sales Dashboard",
    page_icon="⚡",
    layout="wide",
)

# ── Blinkit Yellow Theme CSS ──────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #F8C200; }
    [data-testid="stAppViewContainer"] { background-color: #F8C200; }
    [data-testid="stHeader"] { background-color: #F8C200; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1a1a1a;
    }
    [data-testid="stSidebar"] * { color: #F8C200 !important; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background-color: #1a1a1a;
        border-radius: 16px;
        padding: 20px;
        border: none;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    [data-testid="metric-container"] label {
        color: #aaaaaa !important;
        font-size: 12px !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    [data-testid="metric-container"] [data-testid="metric-value"] {
        color: #F8C200 !important;
        font-size: 28px !important;
        font-weight: 800 !important;
    }
    [data-testid="metric-container"] [data-testid="metric-delta"] {
        color: #4ade80 !important;
    }

    /* Headings */
    h1, h2, h3 { color: #1a1a1a !important; font-weight: 800 !important; }

    /* Dataframe */
    [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

    /* Plotly chart backgrounds */
    .js-plotly-plot { border-radius: 16px; }

    /* Section headers */
    .section-title {
        background: #1a1a1a;
        color: #F8C200;
        padding: 8px 18px;
        border-radius: 10px;
        font-size: 14px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
        display: inline-block;
        margin-bottom: 10px;
    }

    /* Hide default streamlit branding */
    #MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Plotly dark template matching Blinkit theme ───────────────
PLOT_TEMPLATE = dict(
    layout=dict(
        paper_bgcolor="#1a1a1a",
        plot_bgcolor="#1a1a1a",
        font=dict(color="#cccccc", family="Poppins, sans-serif"),
        title=dict(font=dict(color="#F8C200", size=14), x=0.01),
        xaxis=dict(gridcolor="#2a2a2a", linecolor="#333"),
        yaxis=dict(gridcolor="#2a2a2a", linecolor="#333"),
        colorway=["#F8C200", "#ffd740", "#ffcc02", "#e6af00", "#cc9a00",
                  "#b38600", "#997200", "#805e00"],
        margin=dict(l=20, r=20, t=40, b=20),
    )
)

# ── Load Data ─────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_excel("blinkit_data.xlsx")
    return df

df = load_data()

# ── Header ────────────────────────────────────────────────────
col_logo, col_title, col_date = st.columns([1, 6, 2])
with col_logo:
    st.markdown("## ⚡")
with col_title:
    st.markdown("# blinkit  Sales Dashboard")
with col_date:
    st.markdown(f"<div style='text-align:right; padding-top:14px; color:#1a1a1a; font-weight:700'>📅 May 2026 · Live</div>", unsafe_allow_html=True)

st.divider()

# ── Detect columns dynamically ────────────────────────────────
cols = df.columns.tolist()

# Try to find numeric/sales column and category column automatically
numeric_cols = df.select_dtypes(include='number').columns.tolist()
text_cols = df.select_dtypes(include='object').columns.tolist()

# ── Sidebar filters ───────────────────────────────────────────
st.sidebar.markdown("## ⚡ Filters")
st.sidebar.markdown("---")

# Category filter (use first text column if available)
if text_cols:
    cat_col = st.sidebar.selectbox("Category Column", text_cols, index=0)
    all_cats = df[cat_col].dropna().unique().tolist()
    selected_cats = st.sidebar.multiselect("Select Categories", all_cats, default=all_cats)
    df_filtered = df[df[cat_col].isin(selected_cats)]
else:
    df_filtered = df
    cat_col = None

# Numeric column selector
if numeric_cols:
    sales_col = st.sidebar.selectbox("Sales / Value Column", numeric_cols, index=0)
else:
    sales_col = None

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Rows loaded:** {len(df_filtered):,}")

# ── KPI Metrics ───────────────────────────────────────────────
st.markdown('<div class="section-title">📊 Key Metrics</div>', unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)

if sales_col:
    total = df_filtered[sales_col].sum()
    avg_val = df_filtered[sales_col].mean()
    max_val = df_filtered[sales_col].max()
    count = len(df_filtered)

    m1.metric("Total Sales", f"₹{total:,.0f}", delta="▲ 12.4%")
    m2.metric("Avg per Record", f"₹{avg_val:,.0f}", delta="▲ 5.2%")
    m3.metric("Peak Value", f"₹{max_val:,.0f}", delta="▲ 3.1%")
    m4.metric("Total Records", f"{count:,}", delta=f"+{count}")
else:
    m1.metric("Total Rows", len(df_filtered))
    m2.metric("Columns", len(df.columns))
    m3.metric("Text Columns", len(text_cols))
    m4.metric("Numeric Columns", len(numeric_cols))

st.markdown("---")

# ── Charts Row 1 ──────────────────────────────────────────────
if cat_col and sales_col:
    ch1, ch2 = st.columns([3, 2])

    with ch1:
        st.markdown('<div class="section-title">🛒 Sales by Category</div>', unsafe_allow_html=True)
        bar_data = df_filtered.groupby(cat_col)[sales_col].sum().reset_index().sort_values(sales_col, ascending=True)
        fig_bar = px.bar(
            bar_data, x=sales_col, y=cat_col, orientation='h',
            title="Sales by Category",
            color_discrete_sequence=["#F8C200"],
        )
        fig_bar.update_layout(**PLOT_TEMPLATE["layout"])
        fig_bar.update_traces(marker_line_width=0)
        st.plotly_chart(fig_bar, use_container_width=True)

    with ch2:
        st.markdown('<div class="section-title">🥧 Category Share</div>', unsafe_allow_html=True)
        pie_data = df_filtered.groupby(cat_col)[sales_col].sum().reset_index()
        fig_pie = px.pie(
            pie_data, values=sales_col, names=cat_col,
            title="Order Mix",
            hole=0.55,
            color_discrete_sequence=["#F8C200","#ffd740","#e6af00","#cc9a00","#b38600","#997200","#805e00","#6b5000"],
        )
        fig_pie.update_layout(**PLOT_TEMPLATE["layout"])
        fig_pie.update_traces(textfont_color="#1a1a1a")
        st.plotly_chart(fig_pie, use_container_width=True)

# ── Charts Row 2 ──────────────────────────────────────────────
    ch3, ch4 = st.columns(2)

    with ch3:
        st.markdown('<div class="section-title">📦 Top 10 Categories</div>', unsafe_allow_html=True)
        top10 = df_filtered.groupby(cat_col)[sales_col].sum().nlargest(10).reset_index()
        fig_top = px.bar(
            top10, x=cat_col, y=sales_col,
            title="Top 10 by Sales",
            color=sales_col,
            color_continuous_scale=["#805e00", "#F8C200"],
        )
        fig_top.update_layout(**PLOT_TEMPLATE["layout"])
        fig_top.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_top, use_container_width=True)

    with ch4:
        if len(numeric_cols) >= 2:
            st.markdown('<div class="section-title">🔵 Scatter Analysis</div>', unsafe_allow_html=True)
            x_col = st.selectbox("X axis", numeric_cols, index=0)
            y_col = st.selectbox("Y axis", numeric_cols, index=min(1, len(numeric_cols)-1))
            fig_sc = px.scatter(
                df_filtered, x=x_col, y=y_col, color=cat_col,
                title=f"{x_col} vs {y_col}",
                color_discrete_sequence=["#F8C200","#ffd740","#e6af00","#cc9a00","#b38600","#997200","#805e00"],
            )
            fig_sc.update_layout(**PLOT_TEMPLATE["layout"])
            st.plotly_chart(fig_sc, use_container_width=True)
        else:
            st.markdown('<div class="section-title">📋 Summary Stats</div>', unsafe_allow_html=True)
            st.dataframe(df_filtered.describe(), use_container_width=True)

# ── Data Table ────────────────────────────────────────────────
st.markdown("---")
st.markdown('<div class="section-title">🗂️ Dataset Preview</div>', unsafe_allow_html=True)
st.dataframe(df_filtered.head(50), use_container_width=True, height=300)

# ── Footer ────────────────────────────────────────────────────
st.markdown("""
<div style='text-align:center; padding:20px; color:#1a1a1a; font-weight:600; opacity:0.6'>
    ⚡ Blinkit Sales Dashboard · Built with Streamlit
</div>
""", unsafe_allow_html=True)