"""
Sahulat Data Cleaning Pipeline
------------------------------
Cleans the three messy Sahulat CSV datasets:
1. customers_messy.csv
2. bookings_messy.csv
3. payments_messy.csv

Produces cleaned CSVs, before-and-after issue counts, and a summary report CSV.
All functions handle missing files, invalid schemas, and edge-case values safely.
"""

from __future__ import annotations

import os
import re
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


# Canonical Karachi area names from the clean Sahulat dataset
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

CITY_MAP: Dict[str, str] = {
    "khi": "Karachi",
    "karachi": "Karachi",
}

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

# Reasonable upper bound for any Sahulat service price (highest service max is 25,000 PKR)
MAX_VALID_PRICE_PKR = 100_000.0


def load_csv_safe(file_path: str, required_columns: Optional[List[str]] = None) -> pd.DataFrame:
    """Load a CSV file safely with clear error messages for missing/empty/corrupt files."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if os.path.getsize(file_path) == 0:
        raise ValueError(f"CSV file is empty: {file_path}")

    try:
        df = pd.read_csv(file_path, dtype=str, keep_default_na=True)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"CSV file has no readable rows: {file_path}") from exc
    except Exception as exc:
        raise ValueError(f"Could not read CSV file '{file_path}': {exc}") from exc

    if df.empty:
        raise ValueError(f"CSV file contains headers but 0 data rows: {file_path}")

    if required_columns:
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            raise ValueError(
                f"Missing required columns in {os.path.basename(file_path)}: {missing_cols}"
            )

    return df


def _make_step(dataset: str, step: str, before_issues: int, after_issues: int, action: str) -> Dict:
    """Create a standardized summary row for before-and-after reporting."""
    return {
        "dataset": dataset,
        "cleaning_step": step,
        "issues_before": int(before_issues),
        "issues_after": int(after_issues),
        "fixed_count": int(max(before_issues - after_issues, 0)),
        "action_taken": action,
    }


def _standardize_area(value: object) -> object:
    """Normalize whitespace, casing, and missing hyphens in Karachi area names."""
    if pd.isna(value):
        return value
    cleaned = re.sub(r"\s+", " ", str(value).strip())
    key = cleaned.lower()
    return AREA_MAP.get(key, cleaned.title())


def _standardize_city(value: object) -> object:
    """Normalize city abbreviations such as 'KHI' to 'Karachi'."""
    if pd.isna(value):
        return value
    cleaned = re.sub(r"\s+", " ", str(value).strip())
    return CITY_MAP.get(cleaned.lower(), cleaned.title())


def clean_customers(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict]]:
    """Clean customers_messy DataFrame and return (cleaned_df, summary_steps)."""
    if df is None or df.empty:
        raise ValueError("Customers DataFrame is empty.")

    required = ["customer_id", "full_name", "email", "area", "city", "signup_date"]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Customers data missing required columns: {missing_cols}")

    out = df.copy()
    steps: List[Dict] = []

    # 1. Strip whitespace and standardize area names
    canonical_areas = set(AREA_MAP.values())
    area_before = int((~out["area"].isin(canonical_areas)).sum())
    out["area"] = out["area"].apply(_standardize_area)
    area_after = int((~out["area"].isin(canonical_areas)).sum())
    steps.append(_make_step("customers", "Standardize area names", area_before, area_after,
                            "Trimmed spaces, fixed casing, restored hyphens"))

    # 2. Standardize city names ('KHI' -> 'Karachi')
    city_before = int((out["city"] != "Karachi").sum())
    out["city"] = out["city"].apply(_standardize_city)
    city_after = int((out["city"] != "Karachi").sum())
    steps.append(_make_step("customers", "Standardize city names", city_before, city_after,
                            "Mapped 'KHI' and variants to 'Karachi'"))

    # 3. Remove duplicate customer_id records (done after text normalization so near-dupes match)
    dup_before = int(out["customer_id"].duplicated().sum())
    out = out.drop_duplicates(subset=["customer_id"], keep="first").reset_index(drop=True)
    dup_after = int(out["customer_id"].duplicated().sum())
    steps.append(_make_step("customers", "Remove duplicate customer IDs", dup_before, dup_after,
                            "Dropped duplicate customer_id rows, keeping first record"))

    # 4. Handle missing emails without dropping valid customers
    email_missing_before = int((out["email"].fillna("").str.strip() == "").sum())
    out["email"] = out["email"].fillna("").str.strip()
    out.loc[out["email"] == "", "email"] = "not_provided@sahulat.pk"
    email_missing_after = int((out["email"].fillna("").str.strip() == "").sum())
    steps.append(_make_step("customers", "Handle missing emails", email_missing_before, email_missing_after,
                            "Replaced missing emails with placeholder 'not_provided@sahulat.pk'"))

    # 5. Parse signup_date cleanly
    parsed_signup = pd.to_datetime(out["signup_date"], errors="coerce")
    date_before = int(parsed_signup.isna().sum())
    out["signup_date"] = parsed_signup.dt.strftime("%Y-%m-%d")
    date_after = int(out["signup_date"].isna().sum())
    steps.append(_make_step("customers", "Validate signup_date format", date_before, date_after,
                            "Standardized dates to YYYY-MM-DD"))

    return out, steps


def _parse_mixed_datetime(series: pd.Series) -> pd.Series:
    """Parse mixed ISO (YYYY-MM-DD HH:MM:SS) and DD/MM/YYYY HH:MM timestamps safely."""
    iso_parsed = pd.to_datetime(series, format="%Y-%m-%d %H:%M:%S", errors="coerce")
    remaining_mask = iso_parsed.isna() & series.notna()
    if remaining_mask.any():
        dmy_parsed = pd.to_datetime(series[remaining_mask], dayfirst=True, errors="coerce")
        iso_parsed.loc[remaining_mask] = dmy_parsed
    return iso_parsed


def clean_bookings(
    df: pd.DataFrame,
    valid_customer_ids: Optional[set] = None,
) -> Tuple[pd.DataFrame, List[Dict]]:
    """Clean bookings_messy DataFrame and return (cleaned_df, summary_steps)."""
    if df is None or df.empty:
        raise ValueError("Bookings DataFrame is empty.")

    required = ["booking_id", "customer_id", "service_id", "area", "booked_at", "scheduled_for", "status", "quoted_price_pkr"]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Bookings data missing required columns: {missing_cols}")

    out = df.copy()
    steps: List[Dict] = []

    # 1. Remove duplicate bookings
    dup_before = int(out["booking_id"].duplicated().sum())
    out = out.drop_duplicates(subset=["booking_id"], keep="first").reset_index(drop=True)
    dup_after = int(out["booking_id"].duplicated().sum())
    steps.append(_make_step("bookings", "Remove duplicate booking IDs", dup_before, dup_after,
                            "Dropped duplicate booking_id rows"))

    # 2. Remove or flag orphan customer IDs if customer reference list is provided
    if valid_customer_ids:
        orphan_mask = ~out["customer_id"].isin(valid_customer_ids)
        orphan_before = int(orphan_mask.sum())
        out = out.loc[~orphan_mask].reset_index(drop=True)
        orphan_after = int((~out["customer_id"].isin(valid_customer_ids)).sum())
        steps.append(_make_step("bookings", "Remove orphan customer IDs", orphan_before, orphan_after,
                                "Removed bookings with invalid customer_id (e.g., C99999)"))

    # 3. Standardize mixed booked_at date formats
    iso_regex = r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$"
    date_before = int((~out["booked_at"].fillna("").str.match(iso_regex)).sum())
    parsed_booked = _parse_mixed_datetime(out["booked_at"])
    out["booked_at"] = parsed_booked.dt.strftime("%Y-%m-%d %H:%M:%S")
    date_after = int(out["booked_at"].isna().sum())
    steps.append(_make_step("bookings", "Standardize mixed booked_at dates", date_before, date_after,
                            "Parsed DD/MM/YYYY HH:MM and ISO timestamps to YYYY-MM-DD HH:MM:SS"))

    # 4. Standardize lowercase booking statuses
    canonical_statuses = set(STATUS_MAP.values())
    status_before = int((~out["status"].isin(canonical_statuses)).sum())
    out["status"] = out["status"].fillna("").str.strip().str.lower().map(STATUS_MAP).fillna("Pending")
    status_after = int((~out["status"].isin(canonical_statuses)).sum())
    steps.append(_make_step("bookings", "Standardize booking status casing", status_before, status_after,
                            "Normalized lowercase statuses to canonical Title Case"))

    # 5. Clean missing, negative, and extreme quoted_price_pkr values
    numeric_price = pd.to_numeric(out["quoted_price_pkr"], errors="coerce")
    invalid_price_mask = numeric_price.isna() | (numeric_price <= 0) | (numeric_price > MAX_VALID_PRICE_PKR)
    price_before = int(invalid_price_mask.sum())

    # Replace invalid prices with NaN, then impute with the median valid price per service_id
    clean_price = numeric_price.where(~invalid_price_mask, np.nan)
    service_medians = clean_price.groupby(out["service_id"]).transform("median")
    overall_median = float(clean_price.median()) if clean_price.notna().any() else 0.0
    clean_price = clean_price.fillna(service_medians).fillna(overall_median).round(0).astype(int)

    out["quoted_price_pkr"] = clean_price
    price_after = int((out["quoted_price_pkr"].isna() | (out["quoted_price_pkr"] <= 0) | (out["quoted_price_pkr"] > MAX_VALID_PRICE_PKR)).sum())
    steps.append(_make_step("bookings", "Fix missing/negative/extreme prices", price_before, price_after,
                            "Imputed NaN, -1, and 9999999 prices using service_id median"))

    return out, steps


def _parse_pkr_amount(value: object) -> float:
    """Extract numeric amount from numbers or strings like '1570 PKR'."""
    if pd.isna(value):
        return np.nan
    text = str(value).strip()
    match = re.search(r"-?\d+(?:\.\d+)?", text.replace(",", ""))
    if not match:
        return np.nan
    return float(match.group(0))


def clean_payments(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict]]:
    """Clean payments_messy DataFrame and return (cleaned_df, summary_steps)."""
    if df is None or df.empty:
        raise ValueError("Payments DataFrame is empty.")

    required = ["payment_id", "booking_id", "method", "amount_pkr", "paid_at", "is_flagged_fraud"]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Payments data missing required columns: {missing_cols}")

    out = df.copy()
    steps: List[Dict] = []

    # 1. Standardize payment method spelling ('jazz cash' -> 'JazzCash')
    canonical_methods = set(PAYMENT_METHOD_MAP.values())
    method_before = int((~out["method"].isin(canonical_methods)).sum())
    out["method"] = out["method"].fillna("").str.strip().str.lower().map(PAYMENT_METHOD_MAP).fillna("Other")
    method_after = int((~out["method"].isin(canonical_methods)).sum())
    steps.append(_make_step("payments", "Standardize payment method names", method_before, method_after,
                            "Normalized 'jazz cash' and casing variants to 'JazzCash'"))

    # 2. Convert text amounts like '1570 PKR' to numeric PKR integers
    raw_numeric = pd.to_numeric(out["amount_pkr"], errors="coerce")
    amt_before = int((raw_numeric.isna() | (raw_numeric <= 0)).sum())
    parsed_amt = out["amount_pkr"].apply(_parse_pkr_amount)
    valid_median = float(parsed_amt[parsed_amt > 0].median()) if (parsed_amt > 0).any() else 0.0
    parsed_amt = parsed_amt.where(parsed_amt > 0, valid_median).round(0).astype(int)
    out["amount_pkr"] = parsed_amt
    amt_after = int((out["amount_pkr"].isna() | (out["amount_pkr"] <= 0)).sum())
    steps.append(_make_step("payments", "Convert text PKR amounts to numeric", amt_before, amt_after,
                            "Extracted digits from strings like '1570 PKR' into integer column"))

    # 3. Ensure is_flagged_fraud is clean integer 0/1
    out["is_flagged_fraud"] = pd.to_numeric(out["is_flagged_fraud"], errors="coerce").fillna(0).astype(int)

    # 4. Remove duplicate payment_id if any exist (important for edge-case robustness)
    dup_before = int(out["payment_id"].duplicated().sum())
    out = out.drop_duplicates(subset=["payment_id"], keep="first").reset_index(drop=True)
    dup_after = int(out["payment_id"].duplicated().sum())
    steps.append(_make_step("payments", "Check duplicate payment IDs", dup_before, dup_after,
                            "Verified and deduplicated payment_id column"))

    return out, steps


def run_cleaning_pipeline(
    messy_dir: str = "data/messy",
    output_dir: str = "outputs",
) -> Dict[str, object]:
    """Run the full cleaning pipeline on all three messy Sahulat CSVs and export outputs."""
    os.makedirs(output_dir, exist_ok=True)

    customers_raw = load_csv_safe(os.path.join(messy_dir, "customers_messy.csv"))
    bookings_raw = load_csv_safe(os.path.join(messy_dir, "bookings_messy.csv"))
    payments_raw = load_csv_safe(os.path.join(messy_dir, "payments_messy.csv"))

    customers_clean, cust_steps = clean_customers(customers_raw)
    valid_cids = set(customers_clean["customer_id"])

    bookings_clean, book_steps = clean_bookings(bookings_raw, valid_customer_ids=valid_cids)
    payments_clean, pay_steps = clean_payments(payments_raw)

    summary_df = pd.DataFrame(cust_steps + book_steps + pay_steps)

    # Export cleaned CSVs and summary report CSV
    customers_clean.to_csv(os.path.join(output_dir, "customers_clean.csv"), index=False)
    bookings_clean.to_csv(os.path.join(output_dir, "bookings_clean.csv"), index=False)
    payments_clean.to_csv(os.path.join(output_dir, "payments_clean.csv"), index=False)
    summary_df.to_csv(os.path.join(output_dir, "cleaning_summary_report.csv"), index=False)

    return {
        "raw": {
            "customers": customers_raw,
            "bookings": bookings_raw,
            "payments": payments_raw,
        },
        "clean": {
            "customers": customers_clean,
            "bookings": bookings_clean,
            "payments": payments_clean,
        },
        "summary": summary_df,
    }


if __name__ == "__main__":
    results = run_cleaning_pipeline()
    summary = results["summary"]
    print("=== SAHULAT DATA CLEANING SUMMARY ===")
    print(summary.to_string(index=False))
    print(f"\nTotal issues detected: {summary['issues_before'].sum()}")
    print(f"Total issues fixed:    {summary['fixed_count'].sum()}")
    print(f"Remaining issues:      {summary['issues_after'].sum()}")
