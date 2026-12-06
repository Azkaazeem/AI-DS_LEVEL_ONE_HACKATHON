# Sahulat Data Cleaning Pipeline — Program Flowchart

```mermaid
flowchart TD
    A["Start: Load Messy CSVs (customers, bookings, payments)"] --> B{"File Exists, Non-Empty & Valid Columns?"}
    B -- No --> C["Raise Controlled Error & Show Friendly Message"]
    B -- Yes --> D["Step 1: Clean Customers (Normalize area & city, drop duplicate customer_id, fill missing email, validate dates)"]
    D --> E["Step 2: Clean Bookings (Drop duplicate booking_id, remove orphan customer_id, standardize mixed dates & statuses, impute -1/NaN/9999999 prices)"]
    E --> F["Step 3: Clean Payments (Unify 'jazz cash' -> 'JazzCash', parse '1570 PKR' text to integer, validate fraud flag & IDs)"]
    F --> G["Step 4: Compute Before & After Issue Counts"]
    G --> H["Step 5: Export Cleaned CSVs + Summary Report CSV"]
    H --> I["Step 6: Generate 3 Charts + One-Line Insights"]
    I --> J["Step 7: Display in Streamlit Dashboard (English + Roman Urdu)"]
    C --> K["End"]
    J --> K["End"]
```
