"""Three documented test cases (normal, invalid, edge) for Sahulat cleaner."""

import unittest
import pandas as pd

from cleaner import clean_bookings, clean_customers, clean_payments, load_csv_safe


class TestSahulatCleaner(unittest.TestCase):
    def test_01_normal_cleaning(self) -> None:
        """Normal case: standard messy values are cleaned properly."""
        cust, _ = clean_customers(pd.DataFrame([{
            "customer_id": "C00001", "full_name": "Ayesha", "email": None,
            "area": " Clifton ", "city": "KHI", "signup_date": "2026-01-15",
        }]))
        self.assertEqual(cust.loc[0, "area"], "Clifton")
        self.assertEqual(cust.loc[0, "city"], "Karachi")
        self.assertEqual(cust.loc[0, "email"], "not_provided@sahulat.pk")

        book, _ = clean_bookings(pd.DataFrame([{
            "booking_id": "B00001", "customer_id": "C00001", "service_id": "S001",
            "area": "Clifton", "booked_at": "16/08/2025 19:00",
            "scheduled_for": "2025-08-18", "status": "completed", "quoted_price_pkr": "3500",
        }]), valid_customer_ids={"C00001"})
        self.assertEqual(book.loc[0, "booked_at"], "2025-08-16 19:00:00")
        self.assertEqual(book.loc[0, "status"], "Completed")

        pay, _ = clean_payments(pd.DataFrame([{
            "payment_id": "T00001", "booking_id": "B00001", "method": "jazz cash",
            "amount_pkr": "1570 PKR", "paid_at": "2025-08-18 12:00:00", "is_flagged_fraud": "0",
        }]))
        self.assertEqual(pay.loc[0, "method"], "JazzCash")
        self.assertEqual(int(pay.loc[0, "amount_pkr"]), 1570)

    def test_02_invalid_file_and_schema(self) -> None:
        """Invalid case: missing file and bad columns raise controlled errors."""
        with self.assertRaises(FileNotFoundError):
            load_csv_safe("data/messy/missing_file.csv")
        with self.assertRaises(ValueError):
            clean_customers(pd.DataFrame([{"wrong_col": "x"}]))

    def test_03_edge_duplicates_orphans_extreme_prices(self) -> None:
        """Edge case: near-duplicates, orphan C99999, and -1 / 9999999 prices."""
        cust, _ = clean_customers(pd.DataFrame([
            {"customer_id": "C00221", "full_name": "Adeel", "email": "a@b.pk", "area": "DHA", "city": "Karachi", "signup_date": "2026-03-27"},
            {"customer_id": "C00221", "full_name": "Adeel", "email": "a@b.pk", "area": " dha ", "city": "KHI", "signup_date": "2026-03-27"},
        ]))
        self.assertEqual(len(cust), 1)

        book, _ = clean_bookings(pd.DataFrame([
            {"booking_id": "B1", "customer_id": "C00221", "service_id": "S002", "area": "DHA", "booked_at": "2026-05-01 10:00:00", "scheduled_for": "2026-05-02", "status": "no-show", "quoted_price_pkr": "2000"},
            {"booking_id": "B2", "customer_id": "C00221", "service_id": "S002", "area": "DHA", "booked_at": "2026-05-01 11:00:00", "scheduled_for": "2026-05-02", "status": "Pending", "quoted_price_pkr": "-1"},
            {"booking_id": "B3", "customer_id": "C00221", "service_id": "S002", "area": "DHA", "booked_at": "2026-05-01 12:00:00", "scheduled_for": "2026-05-02", "status": "Pending", "quoted_price_pkr": "9999999"},
            {"booking_id": "B4", "customer_id": "C99999", "service_id": "S002", "area": "DHA", "booked_at": "2026-05-01 13:00:00", "scheduled_for": "2026-05-02", "status": "Pending", "quoted_price_pkr": "1500"},
        ]), valid_customer_ids=set(cust["customer_id"]))
        self.assertEqual(len(book), 3)
        self.assertTrue((book["quoted_price_pkr"] == 2000).all())


if __name__ == "__main__":
    unittest.main(verbosity=2)
