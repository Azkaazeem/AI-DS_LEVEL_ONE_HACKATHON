"""
Sahulat Data Cleaning Test Suite (3 Documented Test Cases)
----------------------------------------------------------
Covers:
1. Normal case: standard messy Sahulat records (area, city, dates, status, text PKR, jazz cash)
2. Invalid case: missing file path and missing required columns handled gracefully
3. Edge case: near-duplicate IDs, orphan customer_id, negative/extreme prices (-1, 9999999)
"""

from __future__ import annotations

import os
import sys
import unittest

import pandas as pd

# Allow running from project root or tests/ folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from cleaner import (  # noqa: E402
    clean_bookings,
    clean_customers,
    clean_payments,
    load_csv_safe,
)


class TestSahulatCleaner(unittest.TestCase):
    """Three core test cases required by the FemHack 2026 rubric."""

    def test_01_normal_cleaning(self) -> None:
        """Normal Case: Clean standard messy customer, booking, and payment rows."""
        cust_df = pd.DataFrame([
            {
                "customer_id": "C00001",
                "full_name": "Ayesha Khan",
                "email": None,
                "area": " Clifton ",
                "city": "KHI",
                "signup_date": "2026-01-15",
            }
        ])
        cust_clean, _ = clean_customers(cust_df)
        self.assertEqual(cust_clean.loc[0, "area"], "Clifton")
        self.assertEqual(cust_clean.loc[0, "city"], "Karachi")
        self.assertEqual(cust_clean.loc[0, "email"], "not_provided@sahulat.pk")

        book_df = pd.DataFrame([
            {
                "booking_id": "B00001",
                "customer_id": "C00001",
                "service_id": "S001",
                "area": "Clifton",
                "booked_at": "16/08/2025 19:00",
                "scheduled_for": "2025-08-18",
                "status": "completed",
                "quoted_price_pkr": "3500",
            }
        ])
        book_clean, _ = clean_bookings(book_df, valid_customer_ids={"C00001"})
        self.assertEqual(book_clean.loc[0, "booked_at"], "2025-08-16 19:00:00")
        self.assertEqual(book_clean.loc[0, "status"], "Completed")
        self.assertEqual(int(book_clean.loc[0, "quoted_price_pkr"]), 3500)

        pay_df = pd.DataFrame([
            {
                "payment_id": "T00001",
                "booking_id": "B00001",
                "method": "jazz cash",
                "amount_pkr": "1570 PKR",
                "paid_at": "2025-08-18 12:00:00",
                "is_flagged_fraud": "0",
            }
        ])
        pay_clean, _ = clean_payments(pay_df)
        self.assertEqual(pay_clean.loc[0, "method"], "JazzCash")
        self.assertEqual(int(pay_clean.loc[0, "amount_pkr"]), 1570)

    def test_02_invalid_file_and_schema(self) -> None:
        """Invalid Case: Non-existent CSV and missing required columns raise clear controlled errors."""
        with self.assertRaises(FileNotFoundError):
            load_csv_safe("data/messy/does_not_exist.csv")

        bad_df = pd.DataFrame([{"wrong_col": "value"}])
        with self.assertRaises(ValueError):
            clean_customers(bad_df)

    def test_03_edge_duplicates_orphans_and_extreme_prices(self) -> None:
        """Edge Case: Near-duplicate IDs, orphan C99999 booking, and -1 / 9999999 prices."""
        cust_df = pd.DataFrame([
            {
                "customer_id": "C00221",
                "full_name": "Adeel Raza",
                "email": "adeel@example.pk",
                "area": "DHA",
                "city": "Karachi",
                "signup_date": "2026-03-27",
            },
            {
                "customer_id": "C00221",
                "full_name": "Adeel Raza",
                "email": "adeel@example.pk",
                "area": " dha ",
                "city": "KHI",
                "signup_date": "2026-03-27",
            },
        ])
        cust_clean, _ = clean_customers(cust_df)
        self.assertEqual(len(cust_clean), 1)
        self.assertEqual(cust_clean.loc[0, "area"], "DHA")

        book_df = pd.DataFrame([
            {
                "booking_id": "B00010",
                "customer_id": "C00221",
                "service_id": "S002",
                "area": "DHA",
                "booked_at": "2026-05-01 10:00:00",
                "scheduled_for": "2026-05-02",
                "status": "no-show",
                "quoted_price_pkr": "2000",
            },
            {
                "booking_id": "B00011",
                "customer_id": "C00221",
                "service_id": "S002",
                "area": "DHA",
                "booked_at": "2026-05-01 11:00:00",
                "scheduled_for": "2026-05-02",
                "status": "Pending",
                "quoted_price_pkr": "-1",
            },
            {
                "booking_id": "B00012",
                "customer_id": "C00221",
                "service_id": "S002",
                "area": "DHA",
                "booked_at": "2026-05-01 12:00:00",
                "scheduled_for": "2026-05-02",
                "status": "Pending",
                "quoted_price_pkr": "9999999",
            },
            {
                "booking_id": "B00013",
                "customer_id": "C99999",
                "service_id": "S002",
                "area": "DHA",
                "booked_at": "2026-05-01 13:00:00",
                "scheduled_for": "2026-05-02",
                "status": "Pending",
                "quoted_price_pkr": "1500",
            },
        ])
        book_clean, _ = clean_bookings(book_df, valid_customer_ids=set(cust_clean["customer_id"]))
        self.assertEqual(len(book_clean), 3)
        self.assertTrue((book_clean["quoted_price_pkr"] == 2000).all())
        self.assertEqual(book_clean.loc[0, "status"], "No-show")


if __name__ == "__main__":
    unittest.main(verbosity=2)
