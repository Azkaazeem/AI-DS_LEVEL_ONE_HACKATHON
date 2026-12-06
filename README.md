# Sahulat Data Cleaning & Insights Pipeline (FemHack 2026 — AI&DS Basic)

## Problem Framing for Sahulat
**Sahulat** is a proposed Pakistani super app where households book, pay for, and track everyday services (home services, health, bills, tutoring). Real operational exports often suffer from formatting inconsistencies, duplicate entries, mixed date formats, invalid prices, and text-formatted currency values.

This project provides an end-to-end, error-safe **Data Cleaning Pipeline + Streamlit Dashboard** that cleans `customers_messy.csv`, `bookings_messy.csv`, and `payments_messy.csv`, logs exact **before-and-after issue counts**, exports cleaned CSVs and a summary report, and produces **3 visual charts with one-line insights** (in English and Roman Urdu).

---

## Project Structure
- `cleaner.py` — Safe CSV loader (`load_csv_safe`), dataset cleaners (`clean_customers`, `clean_bookings`, `clean_payments`), and pipeline runner (`run_cleaning_pipeline`).
- `charts.py` — Generates 3 Matplotlib/Seaborn charts and dynamic one-line insights in `outputs/charts/`.
- `app.py` — Interactive Streamlit dashboard (Stretch Goals: Streamlit UI, Roman Urdu labels, Summary Report CSV download).
- `tests/test_cleaner.py` — 3 documented unit tests (`normal`, `invalid`, `edge`).
- `FLOWCHART.md` & `outputs/flowchart.png` — Program flowchart.
- `SLIDES_AND_VIVA_GUIDE.md` — 5-slide outline and viva explanation guide.
- `outputs/` — Generated cleaned CSVs, `cleaning_summary_report.csv`, and chart PNGs.

---

## How to Run

### 1. Run the Cleaning Pipeline (CLI)
```bash
python cleaner.py
```

### 2. Generate the 3 Charts
```bash
python charts.py
```

### 3. Launch the Streamlit Dashboard
```bash
streamlit run app.py
```

### 4. Run the 3 Unit Tests
```bash
python tests/test_cleaner.py
```

---

## Cleaning Steps & Observed Results
Total issues detected and fixed across the synthetic messy datasets: **957 detected -> 957 fixed -> 0 remaining**.

| Dataset | Cleaning Step | Issues Before | Issues After | Action Taken |
|---|---|---:|---:|---|
| customers | Standardize area names | 41 | 0 | Trimmed spaces, fixed casing, restored hyphens |
| customers | Standardize city names | 31 | 0 | Mapped `'KHI'` and variants to `'Karachi'` |
| customers | Remove duplicate customer IDs | 25 | 0 | Dropped duplicate `customer_id` rows |
| customers | Handle missing emails | 40 | 0 | Filled missing emails with `'not_provided@sahulat.pk'` |
| bookings | Remove duplicate booking IDs | 60 | 0 | Dropped duplicate `booking_id` rows |
| bookings | Remove orphan customer IDs | 25 | 0 | Removed bookings with invalid `customer_id` (`C99999`) |
| bookings | Standardize mixed `booked_at` dates | 398 | 0 | Parsed `DD/MM/YYYY HH:MM` and ISO timestamps |
| bookings | Standardize booking status casing | 80 | 0 | Normalized lowercase statuses to Title Case |
| bookings | Fix missing/negative/extreme prices | 177 | 0 | Imputed `NaN`, `-1`, and `9999999` via `service_id` median |
| payments | Standardize payment method names | 50 | 0 | Normalized `'jazz cash'` to `'JazzCash'` |
| payments | Convert text PKR amounts to numeric | 30 | 0 | Extracted digits from strings like `'1570 PKR'` |

---

## Test Case Table (3 Documented Cases)

| Test Case | Type | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| `test_01_normal_cleaning` | Normal | Messy row with `' Clifton '`, `'KHI'`, `'16/08/2025 19:00'`, `'completed'`, `'jazz cash'`, `'1570 PKR'`, `None` email | Standardized `'Clifton'`, `'Karachi'`, `'2025-08-16 19:00:00'`, `'Completed'`, `'JazzCash'`, `1570`, placeholder email | Matched all expected cleaned values | PASS |
| `test_02_invalid_file_and_schema` | Invalid | Non-existent CSV path + DataFrame missing required columns | Raises controlled `FileNotFoundError` and `ValueError` without crashing | Raised expected controlled exceptions | PASS |
| `test_03_edge_duplicates_orphans_and_extreme_prices` | Edge | Near-duplicate `C00221` (`' dha '` vs `'DHA'`), orphan `C99999`, prices `-1` and `9999999`, `'no-show'` status | Deduplicated to 1 customer, orphan removed (3 bookings left), `-1` & `9999999` imputed to `2000`, status `'No-show'` | All assertions matched | PASS |

---

## AI Tools Declaration
- **AI Coding Assistant:** Antigravity (Gemini) was used during FemHack 2026 to help structure the Python cleaning pipeline, generate Streamlit UI scaffolding, draft unit tests, and prepare documentation. All code, outputs, and charts were verified locally against the synthetic Sahulat Data Pack.
