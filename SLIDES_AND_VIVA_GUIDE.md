# 5-Slide Pitch & 2-Minute Viva Guide

## 5-Slide Outline
1. **Slide 1 — Problem Statement (Sahulat Context):**
   - Sahulat super app handles thousands of household bookings, customers, and payments across Karachi.
   - Raw exports contain dirty records: duplicate IDs, `'KHI'` / whitespace areas, mixed dates, `-1` / `9999999` prices, orphan `C99999`, `'jazz cash'`, and `'1570 PKR'` text strings.
2. **Slide 2 — Solution & Architecture (Flowchart):**
   - Show `outputs/flowchart.png` (Load Safely -> Clean Customers -> Clean Bookings -> Clean Payments -> Before/After Report -> 3 Charts -> Streamlit Dashboard).
3. **Slide 3 — Before vs After Cleaning Results:**
   - Show `outputs/charts/chart_1_data_quality.png` + highlight **957 issues detected -> 957 fixed -> 0 remaining**.
4. **Slide 4 — Key Business Insights (Charts 2 & 3):**
   - Show `chart_2_bookings_by_area.png` (Korangi leads with 796 bookings / 9.9%) and `chart_3_payment_methods.png` (Easypaisa leads with 870 transactions / 17.7% of PKR 24.80M volume).
5. **Slide 5 — Testing, Error Handling & Stretch Goals:**
   - 3 passing tests (`normal`, `invalid`, `edge`), Streamlit dashboard with **Roman Urdu + English** labels, and downloadable CSV summary report.

---

## Viva Quick-Explain Cheat Sheet (Line-by-Line Confidence)
- **Why load CSVs with `dtype=str`?** So Pandas does not break or lose `'1570 PKR'` or mixed date strings before we clean them.
- **Why normalize `area` & `city` BEFORE `drop_duplicates(subset=['customer_id'])`?** Because row `C00221` appeared twice with different area/city formatting; keeping the first normalized record removes all 25 duplicate IDs cleanly.
- **How did you fix mixed `booked_at` dates?** First parsed ISO format (`%Y-%m-%d %H:%M:%S`), then used `pd.to_datetime(..., dayfirst=True)` only on the remaining `DD/MM/YYYY HH:MM` rows so days and months never get swapped!
- **How did you handle `-1`, `9999999`, and missing `quoted_price_pkr`?** Marked values `<= 0` or `> 100,000` as invalid (`NaN`), then imputed using the median price of the same `service_id` (e.g., AC Repair gets AC Repair's median, not Electricity Bill's).
- **How did you parse `'1570 PKR'`?** Used regex `r"-?\d+(?:\.\d+)?"` in `_parse_pkr_amount()` to extract numeric digits and convert to integer.
