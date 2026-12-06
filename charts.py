"""
Sahulat Visual Insights (3 Charts + One-Line Insights)
------------------------------------------------------
Generates 3 Matplotlib/Seaborn charts from the cleaned Sahulat datasets
and computes one-line data-backed insights in English and Roman Urdu.
"""

from __future__ import annotations

import os
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid")


def build_chart_1_data_quality(summary_df: pd.DataFrame) -> Tuple[plt.Figure, str, str]:
    """Chart 1: Issues Before vs After Cleaning by Dataset."""
    grouped = (
        summary_df.groupby("dataset", as_index=False)[["issues_before", "issues_after"]]
        .sum()
        .sort_values("issues_before", ascending=False)
    )

    melted = grouped.melt(
        id_vars="dataset",
        value_vars=["issues_before", "issues_after"],
        var_name="Stage",
        value_name="Issue Count",
    )
    melted["Stage"] = melted["Stage"].map({
        "issues_before": "Before Cleaning",
        "issues_after": "After Cleaning",
    })

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    sns.barplot(
        data=melted,
        x="dataset",
        y="Issue Count",
        hue="Stage",
        palette={"Before Cleaning": "#D9534F", "After Cleaning": "#2E8B57"},
        ax=ax,
    )
    ax.set_title("Chart 1: Data Quality Issues Before vs After Cleaning", fontsize=12, fontweight="bold")
    ax.set_xlabel("Dataset")
    ax.set_ylabel("Number of Issues")

    for container in ax.containers:
        ax.bar_label(container, fmt="%d", padding=3, fontsize=9)

    fig.tight_layout()

    total_before = int(summary_df["issues_before"].sum())
    total_fixed = int(summary_df["fixed_count"].sum())
    top_ds = grouped.iloc[0]["dataset"]
    top_count = int(grouped.iloc[0]["issues_before"])

    insight_en = (
        f"Insight: Fixed {total_fixed:,} of {total_before:,} detected issues across all datasets; "
        f"'{top_ds}' had the most errors ({top_count:,})."
    )
    insight_ru = (
        f"Nateeja: Kul {total_before:,} mein se {total_fixed:,} maslay fix kiye gaye; "
        f"sab se zyada ghaltiyan '{top_ds}' mein thin ({top_count:,})."
    )
    return fig, insight_en, insight_ru


def build_chart_2_bookings_by_area(bookings_clean: pd.DataFrame) -> Tuple[plt.Figure, str, str]:
    """Chart 2: Cleaned Bookings Distribution Across Karachi Areas."""
    area_counts = (
        bookings_clean["area"]
        .value_counts()
        .reset_index()
    )
    area_counts.columns = ["Area", "Bookings"]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    sns.barplot(
        data=area_counts,
        y="Area",
        x="Bookings",
        color="#1F77B4",
        ax=ax,
    )
    ax.set_title("Chart 2: Cleaned Bookings by Karachi Area", fontsize=12, fontweight="bold")
    ax.set_xlabel("Total Cleaned Bookings")
    ax.set_ylabel("Karachi Area")

    for container in ax.containers:
        ax.bar_label(container, fmt="%d", padding=3, fontsize=8)

    fig.tight_layout()

    top_area = area_counts.iloc[0]["Area"]
    top_bookings = int(area_counts.iloc[0]["Bookings"])
    total_bookings = len(bookings_clean)
    share_pct = (top_bookings / total_bookings) * 100 if total_bookings else 0.0

    insight_en = (
        f"Insight: {top_area} leads Sahulat demand with {top_bookings:,} bookings "
        f"({share_pct:.1f}% of {total_bookings:,} cleaned bookings)."
    )
    insight_ru = (
        f"Nateeja: {top_area} {top_bookings:,} bookings ({share_pct:.1f}%) ke sath "
        f"Karachi mein sab se zyada demand wala area hai."
    )
    return fig, insight_en, insight_ru


def build_chart_3_payment_methods(payments_clean: pd.DataFrame) -> Tuple[plt.Figure, str, str]:
    """Chart 3: Total Payment Volume (PKR) by Standardized Payment Method."""
    method_df = (
        payments_clean.groupby("method", as_index=False)
        .agg(total_pkr=("amount_pkr", "sum"), tx_count=("payment_id", "count"))
        .sort_values("total_pkr", ascending=False)
    )
    method_df["total_millions"] = method_df["total_pkr"] / 1_000_000.0

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    sns.barplot(
        data=method_df,
        x="method",
        y="total_millions",
        color="#2E8B57",
        ax=ax,
    )
    ax.set_title("Chart 3: Payment Volume (Million PKR) by Method", fontsize=12, fontweight="bold")
    ax.set_xlabel("Standardized Payment Method")
    ax.set_ylabel("Total Volume (Million PKR)")
    plt.setp(ax.get_xticklabels(), rotation=18, ha="right")

    for container in ax.containers:
        ax.bar_label(container, fmt="%.2fM", padding=3, fontsize=8)

    fig.tight_layout()

    top_method = method_df.iloc[0]["method"]
    top_tx = int(method_df.iloc[0]["tx_count"])
    total_vol = float(method_df["total_pkr"].sum())
    top_share = (float(method_df.iloc[0]["total_pkr"]) / total_vol) * 100 if total_vol else 0.0

    insight_en = (
        f"Insight: After unifying 'jazz cash' and 'PKR' strings, {top_method} leads with "
        f"{top_tx:,} transactions ({top_share:.1f}% of PKR {total_vol:,.0f} total volume)."
    )
    insight_ru = (
        f"Nateeja: 'jazz cash' aur 'PKR' text amounts clean karne ke baad {top_method} "
        f"{top_tx:,} transactions ({top_share:.1f}% volume) ke sath sab se aage hai."
    )
    return fig, insight_en, insight_ru


def generate_all_charts(
    summary_df: pd.DataFrame,
    bookings_clean: pd.DataFrame,
    payments_clean: pd.DataFrame,
    charts_dir: str = "outputs/charts",
) -> List[Dict[str, object]]:
    """Build and save all 3 charts with their English and Roman Urdu one-line insights."""
    os.makedirs(charts_dir, exist_ok=True)

    builders = [
        ("chart_1_data_quality.png", build_chart_1_data_quality(summary_df)),
        ("chart_2_bookings_by_area.png", build_chart_2_bookings_by_area(bookings_clean)),
        ("chart_3_payment_methods.png", build_chart_3_payment_methods(payments_clean)),
    ]

    output = []
    for filename, (fig, insight_en, insight_ru) in builders:
        path = os.path.join(charts_dir, filename)
        fig.savefig(path, dpi=150, bbox_inches="tight")
        output.append({
            "filename": filename,
            "path": path,
            "figure": fig,
            "insight_en": insight_en,
            "insight_ru": insight_ru,
        })
    return output


if __name__ == "__main__":
    from cleaner import run_cleaning_pipeline

    res = run_cleaning_pipeline()
    charts = generate_all_charts(
        res["summary"],
        res["clean"]["bookings"],
        res["clean"]["payments"],
    )
    for item in charts:
        print(item["path"])
        print(" ", item["insight_en"])
        print(" ", item["insight_ru"])
