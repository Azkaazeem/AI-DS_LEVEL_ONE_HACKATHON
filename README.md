# Sahulat Data Cleaning & Insights (FemHack 2026 — AI&DS Basic)

Cleans the three messy Sahulat CSV files (`customers_messy.csv`, `bookings_messy.csv`, `payments_messy.csv`), logs before-and-after issue counts, exports cleaned CSVs + `cleaning_summary_report.csv`, and generates 3 charts with one-line insights in a bilingual (Roman Urdu + English) Streamlit dashboard.

## Files
- `cleaner.py` — Data cleaning functions, error handling, CSV export, and 3 charts.
- `app.py` — Streamlit dashboard with Roman Urdu labels and CSV downloads.
- `test_cleaner.py` — 3 unit tests (`normal`, `invalid`, `edge`).

## Run Commands
```bash
python cleaner.py
python test_cleaner.py
streamlit run app.py
```

## Flowchart
```mermaid
flowchart TD
    A["Load Messy CSVs (customers, bookings, payments)"] --> B{"Valid File & Columns?"}
    B -- No --> C["Show Controlled Error"]
    B -- Yes --> D["Clean Customers (area, KHI, dupes, emails)"]
    D --> E["Clean Bookings (dupes, C99999, dates, status, prices)"]
    E --> F["Clean Payments (jazz cash, PKR strings)"]
    F --> G["Export Cleaned CSVs, Summary CSV & 3 Charts"]
    G --> H["Display in Streamlit Dashboard"]
```

## Test Case Table
| Test Case | Type | Input | Expected | Actual | Status |
|---|---|---|---|---|---|
| `test_01_normal_cleaning` | Normal | `' Clifton '`, `'KHI'`, `'16/08/2025 19:00'`, `'completed'`, `'jazz cash'`, `'1570 PKR'`, `None` email | Standardized area, city, ISO date, Title status, `'JazzCash'`, `1570`, placeholder email | Matched all expected values | PASS |
| `test_02_invalid_file_and_schema` | Invalid | Missing CSV path + missing required columns | Raises `FileNotFoundError` and `ValueError` without crashing | Raised expected errors | PASS |
| `test_03_edge_duplicates_orphans_extreme_prices` | Edge | Duplicate `C00221`, orphan `C99999`, prices `-1` and `9999999` | Deduplicated customer, removed orphan, imputed prices to `2000` | All assertions matched | PASS |

## AI Tools Declaration
- **AI Coding Assistant:** Antigravity (Gemini) was used to help write and organize the Python cleaning script, Streamlit UI, unit tests, and README. All code and outputs were verified locally on the synthetic Sahulat Data Pack.
