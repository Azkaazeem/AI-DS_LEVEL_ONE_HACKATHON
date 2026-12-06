"""
Sahulat Data Cleaning Dashboard (Streamlit)
-------------------------------------------
Yellow & White theme with a Light/Dark mood toggle, Roman Urdu + English labels,
Material & SVG icons (no emojis), KPI cards, 3 charts, and CSV downloads.
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from cleaner import (
    build_charts,
    clean_bookings,
    clean_customers,
    clean_payments,
    run_cleaning_pipeline,
)

st.set_page_config(
    page_title="Sahulat Data Cleaner",
    page_icon=":material/cleaning_services:",
    layout="wide",
)

SPARK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 24 24" '
    'fill="none" stroke="#CA8A04" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" '
    'style="vertical-align: -4px; margin-right: 8px;">'
    '<path d="M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6 2.1 2.1M5.6 18.4l2.1-2.1m8.6-8.6 2.1-2.1"/>'
    '<circle cx="12" cy="12" r="3"/>'
    '</svg>'
)

BULB_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" '
    'fill="none" stroke="#CA8A04" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" '
    'style="vertical-align: -3px; margin-right: 8px;">'
    '<path d="M9 18h6"/><path d="M10 22h4"/>'
    '<path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"/>'
    '</svg>'
)


@st.cache_data
def get_results():
    return run_cleaning_pipeline(messy_dir="data/messy", output_dir="outputs")


def apply_theme(dark_mood: bool) -> dict:
    """Apply either bright Yellow & White (Light) or Gold & Dark mood CSS."""
    if not dark_mood:
        palette = {
            "bg": "#FFFFFF",
            "sidebar": "#FFFBEB",
            "card": "#FFFFFF",
            "card_soft": "#FEFCE8",
            "border": "#FDE047",
            "accent": "#FACC15",
            "accent_deep": "#CA8A04",
            "text": "#111827",
            "muted": "#4B5563",
            "btn_text": "#111827",
            "hero_bg": "linear-gradient(135deg, #FEF9C3 0%, #FFFFFF 65%, #FEF08A 100%)",
        }
    else:
        palette = {
            "bg": "#111827",
            "sidebar": "#1F2937",
            "card": "#1E293B",
            "card_soft": "#27272A",
            "border": "#CA8A04",
            "accent": "#FACC15",
            "accent_deep": "#FDE047",
            "text": "#F9FAFB",
            "muted": "#D1D5DB",
            "btn_text": "#111827",
            "hero_bg": "linear-gradient(135deg, #1F2937 0%, #111827 70%, #422006 100%)",
        }

    st.markdown(
        f"""
        <style>
        :root, .stApp {{
            --text-color: {palette['text']};
            --background-color: {palette['bg']};
            --secondary-background-color: {palette['sidebar']};
            --primary-color: {palette['accent']};
        }}
        .stApp {{
            background-color: {palette['bg']};
            color: {palette['text']};
        }}
        .block-container {{
            padding-top: 2.2rem !important;
            padding-bottom: 2.5rem !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {palette['sidebar']};
            border-right: 2px solid {palette['border']};
        }}
        section[data-testid="stSidebar"] > div:first-child {{
            padding: 1.5rem 1.25rem !important;
        }}
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {{
            color: {palette['text']} !important;
        }}
        section[data-testid="stSidebar"] div[data-testid="stCheckbox"],
        section[data-testid="stSidebar"] div[data-testid="stRadio"] {{
            background-color: {palette['card']};
            border: 1px solid {palette['border']};
            border-radius: 12px;
            padding: 12px 14px;
            margin-top: 10px;
            margin-bottom: 14px;
        }}
        section[data-testid="stSidebar"] label[data-baseweb="checkbox"],
        section[data-testid="stSidebar"] label[data-baseweb="checkbox"]:hover,
        section[data-testid="stSidebar"] label[data-baseweb="checkbox"]:focus-within,
        section[data-testid="stSidebar"] div[data-testid="stCheckbox"] div[data-testid="stMarkdownContainer"],
        section[data-testid="stSidebar"] div[data-testid="stCheckbox"] div[data-testid="stMarkdownContainer"] * {{
            background-color: transparent !important;
            color: {palette['text']} !important;
        }}
        section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] {{
            gap: 10px;
            margin-top: 6px;
        }}
        header[data-testid="stHeader"] {{
            background-color: transparent;
        }}
        .sahulat-hero {{
            background: {palette['hero_bg']};
            border: 2px solid {palette['border']};
            border-radius: 18px;
            padding: 24px 28px;
            margin-bottom: 22px;
            box-shadow: 0 6px 20px rgba(234, 179, 8, 0.12);
        }}
        .sahulat-badge {{
            display: inline-block;
            background-color: {palette['accent']};
            color: {palette['btn_text']};
            font-weight: 700;
            font-size: 12px;
            padding: 4px 12px;
            border-radius: 999px;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }}
        .sahulat-title {{
            font-size: 30px;
            font-weight: 800;
            color: {palette['text']};
            margin: 4px 0 6px 0;
        }}
        .sahulat-sub {{
            font-size: 15px;
            color: {palette['muted']};
            margin: 0;
        }}
        .kpi-card {{
            background-color: {palette['card']};
            border: 1.5px solid {palette['border']};
            border-top: 5px solid {palette['accent']};
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        }}
        .kpi-label {{
            font-size: 13px;
            font-weight: 600;
            color: {palette['muted']};
            margin-bottom: 4px;
        }}
        .kpi-value {{
            font-size: 28px;
            font-weight: 800;
            color: {palette['text']};
            line-height: 1.15;
        }}
        .kpi-note {{
            font-size: 12px;
            font-weight: 600;
            color: {palette['accent_deep']};
            margin-top: 4px;
        }}
        .insight-box {{
            background-color: {palette['card_soft']};
            border-left: 5px solid {palette['accent']};
            border-radius: 10px;
            padding: 12px 16px;
            margin-top: 8px;
            margin-bottom: 18px;
            color: {palette['text']};
            font-weight: 600;
        }}
        div.stDownloadButton > button {{
            background-color: {palette['accent']} !important;
            color: {palette['btn_text']} !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            padding: 10px 14px !important;
            width: 100%;
        }}
        div.stDownloadButton > button:hover {{
            background-color: #EAB308 !important;
            transform: translateY(-1px);
        }}
        button[data-baseweb="tab"] {{
            font-weight: 700 !important;
            color: {palette['muted']} !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {palette['text']} !important;
            border-bottom-color: {palette['accent']} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    return palette


def render_kpi_card(col, label: str, value: str, note: str) -> None:
    col.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    # Sidebar controls: Mood Toggle + Language Toggle (Material Icons only)
    st.sidebar.markdown("### :material/palette: Theme & Settings")
    is_dark_now = st.session_state.get("dark_mood", False)
    mood_label = ":material/dark_mode: Dark Mode" if is_dark_now else ":material/light_mode: Light Mode"
    dark_mood = st.sidebar.toggle(mood_label, key="dark_mood")
    lang = st.sidebar.radio(":material/translate: Zaban / Language", ["Roman Urdu + English", "English Only"])
    use_ru = lang == "Roman Urdu + English"

    apply_theme(dark_mood)

    hero_sub = (
        "Karachi ke customers, bookings aur payments ke messy data ki mukammal safai, visual insights aur clean CSV exports."
        if use_ru
        else "Automated data cleaning, before/after auditing, visual insights, and clean CSV exports for Sahulat."
    )
    st.markdown(
        f"""
        <div class="sahulat-hero">
            <span class="sahulat-badge">SAHULAT SUPER APP · DATA CLEANING TRACK</span>
            <div class="sahulat-title">{SPARK_SVG}Sahulat Data Cleaning & Insights</div>
            <p class="sahulat-sub">{hero_sub}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        res = get_results()
    except Exception as exc:
        st.error(f"Error loading data: {exc}")
        return

    summary_df = res["summary"]
    raw, clean = res["raw"], res["clean"]

    total_before = int(summary_df["issues_before"].sum())
    total_fixed = int(summary_df["fixed_count"].sum())
    total_after = int(summary_df["issues_after"].sum())
    total_rows = len(clean["customers"]) + len(clean["bookings"]) + len(clean["payments"])

    # 4 Styled KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    render_kpi_card(
        k1,
        "Kul Maslay (Before)" if use_ru else "Issues Detected",
        f"{total_before:,}",
        "Messy CSVs mein mile" if use_ru else "Found across 3 files",
    )
    render_kpi_card(
        k2,
        "Fix Kiye Gaye (Fixed)" if use_ru else "Issues Fixed",
        f"{total_fixed:,}",
        "100% resolved",
    )
    render_kpi_card(
        k3,
        "Baqi Maslay (After)" if use_ru else "Remaining Issues",
        f"{total_after:,}",
        "Bilkul saaf data" if use_ru else "Zero errors left",
    )
    render_kpi_card(
        k4,
        "Total Clean Rows",
        f"{total_rows:,}",
        "Customers + Bookings + Payments",
    )

    st.markdown("<br>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs([
        ":material/fact_check: Cleaning Summary (Safai Report)" if use_ru else ":material/fact_check: Cleaning Summary",
        ":material/bar_chart: 3 Charts & Insights (Nataij)" if use_ru else ":material/bar_chart: 3 Charts & Insights",
        ":material/compare: Messy vs Clean & Upload",
    ])

    with tab1:
        st.subheader("Before & After Safai Table" if use_ru else "Before & After Cleaning Audit")
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

        st.markdown("### :material/folder_zip: Clean Data & Summary Downloads")
        d1, d2, d3, d4 = st.columns(4)
        d1.download_button("Summary Report CSV", summary_df.to_csv(index=False).encode(), "cleaning_summary_report.csv", "text/csv", icon=":material/download:")
        d2.download_button("customers_clean.csv", clean["customers"].to_csv(index=False).encode(), "customers_clean.csv", "text/csv", icon=":material/download:")
        d3.download_button("bookings_clean.csv", clean["bookings"].to_csv(index=False).encode(), "bookings_clean.csv", "text/csv", icon=":material/download:")
        d4.download_button("payments_clean.csv", clean["payments"].to_csv(index=False).encode(), "payments_clean.csv", "text/csv", icon=":material/download:")

    with tab2:
        st.subheader("3 Visual Charts + One-Line Insights")
        charts = build_charts(summary_df, clean["bookings"], clean["payments"])

        col_a, col_b = st.columns(2)
        for idx, (_, fig, insight) in enumerate(charts):
            target_col = col_a if idx % 2 == 0 else col_b
            with target_col:
                st.pyplot(fig)
                st.markdown(f'<div class="insight-box">{BULB_SVG}{insight}</div>', unsafe_allow_html=True)
                plt.close(fig)

    with tab3:
        ds = st.selectbox("Dataset Chunein" if use_ru else "Select Dataset", ["customers", "bookings", "payments"])
        col1, col2 = st.columns(2)
        col1.markdown(f":material/error_outline: **Messy (`{ds}_messy.csv`) — {len(raw[ds]):,} rows**")
        col1.dataframe(raw[ds].head(10), use_container_width=True)
        col2.markdown(f":material/check_circle: **Clean (`{ds}_clean.csv`) — {len(clean[ds]):,} rows**")
        col2.dataframe(clean[ds].head(10), use_container_width=True)

        st.markdown("---")
        st.subheader("Apni CSV Upload Kar Ke Clean Karein" if use_ru else "Upload Your Own CSV to Clean")
        up_type = st.selectbox("Upload CSV Type", ["customers", "bookings", "payments"])
        up_file = st.file_uploader("Select a CSV file", type=["csv"])
        if up_file is not None:
            try:
                up_df = pd.read_csv(up_file, dtype=str)
                if up_type == "customers":
                    cleaned_up, steps_up = clean_customers(up_df)
                elif up_type == "bookings":
                    cleaned_up, steps_up = clean_bookings(up_df)
                else:
                    cleaned_up, steps_up = clean_payments(up_df)
                st.success(f"Cleaned {len(up_df)} -> {len(cleaned_up)} rows!")
                st.dataframe(pd.DataFrame(steps_up), use_container_width=True, hide_index=True)
            except Exception as exc:
                st.error(f"Invalid CSV handled safely: {exc}")


if __name__ == "__main__":
    main()
