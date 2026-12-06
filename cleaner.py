"""
Sahulat Data Cleaning & Charts Pipeline
---------------------------------------
Cleans customers_messy.csv, bookings_messy.csv, and payments_messy.csv,
exports cleaned CSVs + summary report CSV, and generates 3 charts.
"""

from __future__ import annotations

import os
import re
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")

AREA_MAP: Dict[str, str] = {
    "clifton": "Clifton",
    "dha": "DHA",
    "fb area": "FB Area",
    "gulistan e johar": "Gulistan-e-Johar",
    "gulistan-e-johar": "Gulistan-e-Johar",
    "gulshan e iqbal": "Gulshan-e-Iqbal",
    "gulshan-e-iqbal": "Gulshan-e-Iqbal",
    "korangi": "Korangi",
    "lyari": "Lyari",
    "malir": "Malir",
    "nazimabad": "Nazimabad",
    "north nazimabad": "North Nazimabad",
    "pechs": "PECHS",
    "saddar": "Saddar",
}

CITY_MAP: Dict[str, str] = {"khi": "Karachi", "karachi": "Karachi"}

STATUS_MAP: Dict[str, str] = {
    "completed": "Completed",
    "cancelled": "Cancelled",
    "in progress": "In Progress",
    "no-show": "No-show",
    "pending": "Pending",
}

PAYMENT_METHOD_MAP: Dict[str, str] = {
    "card": "Card",
    "cash on service": "Cash on Service",
    "easypaisa": "Easypaisa",
    "jazzcash": "JazzCash",
    "jazz cash": "JazzCash",
    "raast": "Raast",
    "sahulat wallet": "Sahulat Wallet",
}

MAX_VALID_PRICE_PKR = 100_000.0


def load_csv_safe(file_path: str) -> pd.DataFrame:
    """Load a CSV file safely without crashing on missing or empty files."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    if os.path.getsize(file_path) == 0:
        raise ValueError(f"CSV file is empty: {file_path}")

    df = pd.read_csv(file_path, dtype=str, keep_default_na=True)
    if df.empty:
        raise ValueError(f"CSV file has 0 rows: {file_path}")
    return df


def _step(dataset: str, name: str, before: int, after: int, action: str) -> Dict:
    return {
        "dataset": dataset,
        "cleaning_step": name,
        "issues_before": int(before),
        "issues_after": int(after),
        "fixed_count": int(max(before - after, 0)),
        "action_taken": action,
    }


def clean_customers(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict]]:
    """Clean customers_messy data and return (cleaned_df, steps)."""
    required = ["customer_id", "full_name", "email", "area", "city", "signup_date"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Customers data missing columns: {missing}")

    out = df.copy()
    steps: List[Dict] = []

    # 1. Area names (spaces, casing, missing hyphens)
    valid_areas = set(AREA_MAP.values())
    area_before = int((~out["area"].isin(valid_areas)).sum())
    out["area"] = out["area"].apply(
        lambda v: AREA_MAP.get(re.sub(r"\s+", " ", str(v).strip()).lower(), str(v).strip().title())
        if pd.notna(v) else v
    )
    steps.append(_step("customers", "Standardize area names", area_before,
                       int((~out["area"].isin(valid_areas)).sum()),
                       "Trimmed spaces, fixed casing, restored hyphens"))

    # 2. City names ('KHI' -> 'Karachi')
    city_before = int((out["city"] != "Karachi").sum())
    out["city"] = out["city"].apply(
        lambda v: CITY_MAP.get(str(v).strip().lower(), str(v).strip().title()) if pd.notna(v) else v
    )
    steps.append(_step("customers", "Standardize city names", city_before,
                       int((out["city"] != "Karachi").sum()),
                       "Mapped 'KHI' to 'Karachi'"))

    # 3. Duplicate customer_id rows
    dup_before = int(out["customer_id"].duplicated().sum())
    out = out.drop_duplicates(subset=["customer_id"], keep="first").reset_index(drop=True)
    steps.append(_step("customers", "Remove duplicate customer IDs", dup_before,
                       int(out["customer_id"].duplicated().sum()),
                       "Dropped duplicate customer_id rows"))

    # 4. Missing emails
    email_before = int((out["email"].fillna("").str.strip() == "").sum())
    out["email"] = out["email"].fillna("").str.strip().replace("", "not_provided@sahulat.pk")
    steps.append(_step("customers", "Handle missing emails", email_before,
                       int((out["email"] == "").sum()),
                       "Filled missing emails with 'not_provided@sahulat.pk'"))

    return out, steps


def clean_bookings(df: pd.DataFrame, valid_customer_ids: Optional[set] = None) -> Tuple[pd.DataFrame, List[Dict]]:
    """Clean bookings_messy data and return (cleaned_df, steps)."""
    required = ["booking_id", "customer_id", "service_id", "area", "booked_at", "scheduled_for", "status", "quoted_price_pkr"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Bookings data missing columns: {missing}")

    out = df.copy()
    steps: List[Dict] = []

    # 1. Duplicate booking_id rows
    dup_before = int(out["booking_id"].duplicated().sum())
    out = out.drop_duplicates(subset=["booking_id"], keep="first").reset_index(drop=True)
    steps.append(_step("bookings", "Remove duplicate booking IDs", dup_before,
                       int(out["booking_id"].duplicated().sum()),
                       "Dropped duplicate booking_id rows"))

    # 2. Orphan customer IDs (e.g., C99999)
    if valid_customer_ids:
        orphan_mask = ~out["customer_id"].isin(valid_customer_ids)
        orphan_before = int(orphan_mask.sum())
        out = out.loc[~orphan_mask].reset_index(drop=True)
        steps.append(_step("bookings", "Remove orphan customer IDs", orphan_before,
                           int((~out["customer_id"].isin(valid_customer_ids)).sum()),
                           "Removed bookings with invalid customer_id (e.g., C99999)"))

    # 3. Mixed date formats in booked_at
    iso_mask = out["booked_at"].fillna("").str.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
    date_before = int((~iso_mask).sum())
    parsed = pd.to_datetime(out["booked_at"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    need_dmy = parsed.isna() & out["booked_at"].notna()
    parsed.loc[need_dmy] = pd.to_datetime(out.loc[need_dmy, "booked_at"], dayfirst=True, errors="coerce")
    out["booked_at"] = parsed.dt.strftime("%Y-%m-%d %H:%M:%S")
    steps.append(_step("bookings", "Standardize mixed booked_at dates", date_before,
                       int(out["booked_at"].isna().sum()),
                       "Converted DD/MM/YYYY HH:MM and ISO to YYYY-MM-DD HH:MM:SS"))

    # 4. Lowercase statuses
    valid_statuses = set(STATUS_MAP.values())
    status_before = int((~out["status"].isin(valid_statuses)).sum())
    out["status"] = out["status"].fillna("").str.strip().str.lower().map(STATUS_MAP).fillna("Pending")
    steps.append(_step("bookings", "Standardize booking statuses", status_before,
                       int((~out["status"].isin(valid_statuses)).sum()),
                       "Normalized lowercase statuses to Title Case"))

    # 5. Missing, negative (-1), and extreme (9999999) prices
    num_price = pd.to_numeric(out["quoted_price_pkr"], errors="coerce")
    bad_price = num_price.isna() | (num_price <= 0) | (num_price > MAX_VALID_PRICE_PKR)
    price_before = int(bad_price.sum())
    clean_price = num_price.where(~bad_price, np.nan)
    service_medians = clean_price.groupby(out["service_id"]).transform("median")
    overall_median = float(clean_price.median()) if clean_price.notna().any() else 0.0
    out["quoted_price_pkr"] = clean_price.fillna(service_medians).fillna(overall_median).round(0).astype(int)
    steps.append(_step("bookings", "Fix missing/negative/extreme prices", price_before, 0,
                       "Imputed NaN, -1, and 9999999 using service_id median"))

    return out, steps


def clean_payments(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict]]:
    """Clean payments_messy data and return (cleaned_df, steps)."""
    required = ["payment_id", "booking_id", "method", "amount_pkr", "paid_at", "is_flagged_fraud"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Payments data missing columns: {missing}")

    out = df.copy()
    steps: List[Dict] = []

    # 1. Payment method spelling ('jazz cash' -> 'JazzCash')
    valid_methods = set(PAYMENT_METHOD_MAP.values())
    method_before = int((~out["method"].isin(valid_methods)).sum())
    out["method"] = out["method"].fillna("").str.strip().str.lower().map(PAYMENT_METHOD_MAP).fillna("Other")
    steps.append(_step("payments", "Standardize payment methods", method_before,
                       int((~out["method"].isin(valid_methods)).sum()),
                       "Normalized 'jazz cash' to 'JazzCash'"))

    # 2. Text amounts like '1570 PKR'
    raw_num = pd.to_numeric(out["amount_pkr"], errors="coerce")
    amt_before = int((raw_num.isna() | (raw_num <= 0)).sum())
    parsed_amt = out["amount_pkr"].apply(
        lambda v: float(m.group(0)) if pd.notna(v) and (m := re.search(r"-?\d+(?:\.\d+)?", str(v))) else np.nan
    )
    med = float(parsed_amt[parsed_amt > 0].median()) if (parsed_amt > 0).any() else 0.0
    out["amount_pkr"] = parsed_amt.where(parsed_amt > 0, med).round(0).astype(int)
    steps.append(_step("payments", "Convert text PKR amounts to numeric", amt_before,
                       int((out["amount_pkr"] <= 0).sum()),
                       "Extracted digits from strings like '1570 PKR'"))

    out["is_flagged_fraud"] = pd.to_numeric(out["is_flagged_fraud"], errors="coerce").fillna(0).astype(int)
    return out, steps


def build_charts(summary_df: pd.DataFrame, bookings_clean: pd.DataFrame, payments_clean: pd.DataFrame) -> List[Tuple[str, plt.Figure, str]]:
    """Build 3 Matplotlib charts and return list of (filename, figure, insight)."""
    charts: List[Tuple[str, plt.Figure, str]] = []

    # Chart 1: Before vs After Issues
    grouped = summary_df.groupby("dataset", as_index=False)[["issues_before", "issues_after"]].sum()
    melted = grouped.melt(id_vars="dataset", value_vars=["issues_before", "issues_after"], var_name="Stage", value_name="Issues")
    melted["Stage"] = melted["Stage"].map({"issues_before": "Before", "issues_after": "After"})
    fig1, ax1 = plt.subplots(figsize=(7, 4))
    sns.barplot(data=melted, x="dataset", y="Issues", hue="Stage", palette={"Before": "#F59E0B", "After": "#10B981"}, ax=ax1)
    ax1.set_title("Chart 1: Data Quality Issues Before vs After Cleaning", fontweight="bold")
    for c in ax1.containers:
        ax1.bar_label(c, fmt="%d", padding=3)
    fig1.tight_layout()
    top_ds = grouped.sort_values("issues_before", ascending=False).iloc[0]
    insight1 = f"Fixed {int(summary_df['fixed_count'].sum())} total issues; '{top_ds['dataset']}' had the most ({int(top_ds['issues_before'])})."
    charts.append(("chart_1_data_quality.png", fig1, insight1))

    # Chart 2: Bookings by Karachi Area
    area_df = bookings_clean["area"].value_counts().reset_index()
    area_df.columns = ["Area", "Bookings"]
    fig2, ax2 = plt.subplots(figsize=(7, 4.4))
    sns.barplot(data=area_df, y="Area", x="Bookings", color="#EAB308", ax=ax2)
    ax2.set_title("Chart 2: Cleaned Bookings by Karachi Area", fontweight="bold")
    for c in ax2.containers:
        ax2.bar_label(c, fmt="%d", padding=3, fontsize=8)
    fig2.tight_layout()
    top_area = area_df.iloc[0]
    pct2 = (int(top_area["Bookings"]) / len(bookings_clean)) * 100
    insight2 = f"{top_area['Area']} leads Sahulat demand with {int(top_area['Bookings']):,} bookings ({pct2:.1f}% of {len(bookings_clean):,})."
    charts.append(("chart_2_bookings_by_area.png", fig2, insight2))

    # Chart 3: Payment Volume by Method
    pay_df = payments_clean.groupby("method", as_index=False).agg(total_pkr=("amount_pkr", "sum"), tx=("payment_id", "count")).sort_values("total_pkr", ascending=False)
    pay_df["millions"] = pay_df["total_pkr"] / 1_000_000.0
    fig3, ax3 = plt.subplots(figsize=(7, 4))
    sns.barplot(data=pay_df, x="method", y="millions", color="#D97706", ax=ax3)
    ax3.set_title("Chart 3: Payment Volume (Million PKR) by Method", fontweight="bold")
    ax3.set_ylabel("Million PKR")
    plt.setp(ax3.get_xticklabels(), rotation=18, ha="right")
    for c in ax3.containers:
        ax3.bar_label(c, fmt="%.2fM", padding=3, fontsize=8)
    fig3.tight_layout()
    top_m = pay_df.iloc[0]
    pct3 = (float(top_m["total_pkr"]) / float(pay_df["total_pkr"].sum())) * 100
    insight3 = f"{top_m['method']} leads with {int(top_m['tx'])} transactions ({pct3:.1f}% of PKR {int(pay_df['total_pkr'].sum()):,} volume)."
    charts.append(("chart_3_payment_methods.png", fig3, insight3))

    return charts


def run_cleaning_pipeline(messy_dir: str = "data/messy", output_dir: str = "outputs") -> Dict[str, object]:
    """Run cleaning, save cleaned CSVs, summary report CSV, and 3 chart PNGs."""
    os.makedirs(output_dir, exist_ok=True)

    cust_raw = load_csv_safe(os.path.join(messy_dir, "customers_messy.csv"))
    book_raw = load_csv_safe(os.path.join(messy_dir, "bookings_messy.csv"))
    pay_raw = load_csv_safe(os.path.join(messy_dir, "payments_messy.csv"))

    cust_clean, cust_steps = clean_customers(cust_raw)
    book_clean, book_steps = clean_bookings(book_raw, valid_customer_ids=set(cust_clean["customer_id"]))
    pay_clean, pay_steps = clean_payments(pay_raw)

    summary_df = pd.DataFrame(cust_steps + book_steps + pay_steps)

    cust_clean.to_csv(os.path.join(output_dir, "customers_clean.csv"), index=False)
    book_clean.to_csv(os.path.join(output_dir, "bookings_clean.csv"), index=False)
    pay_clean.to_csv(os.path.join(output_dir, "payments_clean.csv"), index=False)
    summary_df.to_csv(os.path.join(output_dir, "cleaning_summary_report.csv"), index=False)

    charts = build_charts(summary_df, book_clean, pay_clean)
    for fname, fig, _ in charts:
        fig.savefig(os.path.join(output_dir, fname), dpi=150, bbox_inches="tight")
        plt.close(fig)

    return {
        "raw": {"customers": cust_raw, "bookings": book_raw, "payments": pay_raw},
        "clean": {"customers": cust_clean, "bookings": book_clean, "payments": pay_clean},
        "summary": summary_df,
    }


if __name__ == "__main__":
    res = run_cleaning_pipeline()
    print(res["summary"].to_string(index=False))
    print(f"\nTotal fixed: {res['summary']['fixed_count'].sum()} | Remaining: {res['summary']['issues_after'].sum()}")
