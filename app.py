"""
Sahulat Data Cleaning & Insights Dashboard (Streamlit)
----------------------------------------------------
Stretch Goals Included:
1. Interactive Streamlit UI instead of plain text menu
2. Bilingual English + Roman Urdu labels
3. Summary report exported to CSV (plus cleaned CSV downloads)
"""

from __future__ import annotations

import os
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from charts import (
    build_chart_1_data_quality,
    build_chart_2_bookings_by_area,
    build_chart_3_payment_methods,
    generate_all_charts,
)
from cleaner import (
    clean_bookings,
    clean_customers,
    clean_payments,
    run_cleaning_pipeline,
)


st.set_page_config(
    page_title="Sahulat Data Cleaner | Safai Dashboard",
    page_icon="🧹",
    layout="wide",
)


@st.cache_data
def load_pipeline_results():
    """Run the Sahulat cleaning pipeline and save outputs + charts."""
    results = run_cleaning_pipeline(messy_dir="data/messy", output_dir="outputs")
    generate_all_charts(
        results["summary"],
        results["clean"]["bookings"],
        results["clean"]["payments"],
        charts_dir="outputs/charts",
    )
    return results


def main() -> None:
    st.title("🧹 Sahulat Data Cleaning & Insights")
    st.caption("Sahulat Super App · Messy Data ki Safai, Before/After Counts aur Visual Nataij")

    # Bilingual label toggle (Stretch Goal: Roman Urdu labels)
    lang_mode = st.sidebar.radio(
        "Zaban / Language",
        ["Roman Urdu + English", "English Only"],
        index=0,
    )
    use_ru = lang_mode == "Roman Urdu + English"

    st.sidebar.markdown("---")
    st.sidebar.info(
        "Ye app `customers_messy.csv`, `bookings_messy.csv`, aur `payments_messy.csv` ko clean kar ke "
        "before/after counts, 3 charts aur CSV reports banata hai."
        if use_ru
        else "This app cleans all three messy Sahulat CSV files, shows before/after counts, 3 charts, and exports CSV reports."
    )

    try:
        results = load_pipeline_results()
    except Exception as exc:
        st.error(f"Pipeline run karne mein error aaya / Pipeline error: {exc}")
        return

    summary_df: pd.DataFrame = results["summary"]
    raw = results["raw"]
    clean = results["clean"]

    # Top KPI Row
    total_before = int(summary_df["issues_before"].sum())
    total_fixed = int(summary_df["fixed_count"].sum())
    total_after = int(summary_df["issues_after"].sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Kul Maslay (Before)" if use_ru else "Issues Detected (Before)",
        f"{total_before:,}",
    )
    c2.metric(
        "Fix Kiye Gaye (Fixed)" if use_ru else "Issues Fixed",
        f"{total_fixed:,}",
    )
    c3.metric(
        "Baqi Maslay (After)" if use_ru else "Remaining Issues (After)",
        f"{total_after:,}",
    )
    c4.metric(
        "Clean Records Total" if use_ru else "Total Cleaned Rows",
        f"{len(clean['customers']) + len(clean['bookings']) + len(clean['payments']):,}",
    )

    tab1, tab2, tab3 = st.tabs([
        "📊 Cleaning Summary (Safai Report)" if use_ru else "📊 Cleaning Summary",
        "📈 3 Charts & Insights (Nataij)" if use_ru else "📈 3 Charts & Insights",
        "🧪 Custom Upload & Data Preview" if use_ru else "🧪 Custom Upload & Data Preview",
    ])

    with tab1:
        st.subheader(
            "Before & After Safai Summary Table" if use_ru else "Before & After Cleaning Summary Table"
        )
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

        st.markdown("### Exports / Downloads")
        d1, d2, d3, d4 = st.columns(4)
        d1.download_button(
            "⬇️ Summary Report CSV" if use_ru else "⬇️ Download Summary CSV",
            data=summary_df.to_csv(index=False).encode("utf-8"),
            file_name="cleaning_summary_report.csv",
            mime="text/csv",
        )
        d2.download_button(
            "⬇️ customers_clean.csv",
            data=clean["customers"].to_csv(index=False).encode("utf-8"),
            file_name="customers_clean.csv",
            mime="text/csv",
        )
        d3.download_button(
            "⬇️ bookings_clean.csv",
            data=clean["bookings"].to_csv(index=False).encode("utf-8"),
            file_name="bookings_clean.csv",
            mime="text/csv",
        )
        d4.download_button(
            "⬇️ payments_clean.csv",
            data=clean["payments"].to_csv(index=False).encode("utf-8"),
            file_name="payments_clean.csv",
            mime="text/csv",
        )

    with tab2:
        st.subheader("3 Visual Charts + One-Line Insights" if use_ru else "3 Visual Charts + One-Line Insights")

        fig1, in1_en, in1_ru = build_chart_1_data_quality(summary_df)
        st.pyplot(fig1)
        st.success(in1_ru if use_ru else in1_en)
        plt.close(fig1)

        st.markdown("---")
        fig2, in2_en, in2_ru = build_chart_2_bookings_by_area(clean["bookings"])
        st.pyplot(fig2)
        st.success(in2_ru if use_ru else in2_en)
        plt.close(fig2)

        st.markdown("---")
        fig3, in3_en, in3_ru = build_chart_3_payment_methods(clean["payments"])
        st.pyplot(fig3)
        st.success(in3_ru if use_ru else in3_en)
        plt.close(fig3)

    with tab3:
        st.subheader("Messy vs Clean Data Dekhein" if use_ru else "Compare Messy vs Clean Data")
        choice = st.selectbox(
            "Dataset Chunein" if use_ru else "Choose Dataset",
            ["customers", "bookings", "payments"],
        )
        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown(f"**Messy (`{choice}_messy.csv`) — {len(raw[choice]):,} rows**")
            st.dataframe(raw[choice].head(15), use_container_width=True)
        with col_right:
            st.markdown(f"**Clean (`{choice}_clean.csv`) — {len(clean[choice]):,} rows**")
            st.dataframe(clean[choice].head(15), use_container_width=True)

        st.markdown("---")
        st.subheader(
            "Apni CSV Upload Kar Ke Clean Karein (Error-Safe)" if use_ru else "Upload a CSV to Test Cleaning (Error-Safe)"
        )
        dataset_type = st.selectbox(
            "Uploaded CSV kis type ki hai?" if use_ru else "Uploaded CSV Type",
            ["customers", "bookings", "payments"],
            key="upload_type",
        )
        uploaded_file = st.file_uploader("CSV file select karein", type=["csv"])
        if uploaded_file is not None:
            try:
                user_df = pd.read_csv(uploaded_file, dtype=str)
                if dataset_type == "customers":
                    cleaned_user, user_steps = clean_customers(user_df)
                elif dataset_type == "bookings":
                    cleaned_user, user_steps = clean_bookings(user_df)
                else:
                    cleaned_user, user_steps = clean_payments(user_df)

                st.success(
                    f"Safai mukammal! {len(user_df)} rows -> {len(cleaned_user)} clean rows."
                    if use_ru
                    else f"Cleaned successfully! {len(user_df)} rows -> {len(cleaned_user)} clean rows."
                )
                st.dataframe(pd.DataFrame(user_steps), use_container_width=True, hide_index=True)
                st.download_button(
                    "⬇️ Download Cleaned Uploaded CSV",
                    data=cleaned_user.to_csv(index=False).encode("utf-8"),
                    file_name=f"{dataset_type}_uploaded_clean.csv",
                    mime="text/csv",
                )
            except Exception as exc:
                st.error(
                    f"File invalid hai ya columns ghalat hain (Handled safely): {exc}"
                    if use_ru
                    else f"Invalid CSV or missing columns (Handled safely): {exc}"
                )


if __name__ == "__main__":
    main()
