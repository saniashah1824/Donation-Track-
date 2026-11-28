"""Automated tests for DonationTrack.

Keep this file in the same folder as main.py (inside the project ZIP), or beside
DonationTrack_main_updated.py if using the separate source download.

Run:
    python test_donationtrack.py

Tests use temporary folders and do not alter your real project CSV files.
"""
import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_FOLDER = Path(__file__).resolve().parent
MAIN_CANDIDATES = [
    PROJECT_FOLDER / "main.py",
    PROJECT_FOLDER / "DonationTrack_main_updated.py",
    PROJECT_FOLDER / "DonationTrack_main.py",
]
MAIN_FILE = next((path for path in MAIN_CANDIDATES if path.exists()), None)


class DonationTrackTests(unittest.TestCase):
    def setUp(self):
        if MAIN_FILE is None:
            self.fail(
                "Could not find the DonationTrack source. Keep main.py or "
                "DonationTrack_main_updated.py beside this test file."
            )
        self.temp_folder = tempfile.TemporaryDirectory(prefix="donationtrack_test_")
        self.test_dir = Path(self.temp_folder.name)
        self.test_main = self.test_dir / "main.py"
        shutil.copy(MAIN_FILE, self.test_main)

    def tearDown(self):
        self.temp_folder.cleanup()

    def run_app(self, user_inputs, working_directory=None):
        result = subprocess.run(
            [sys.executable, str(self.test_main)],
            cwd=working_directory or self.test_dir,
            input=("\n".join(user_inputs) + "\n") if user_inputs else "",
            text=True,
            capture_output=True,
            timeout=15
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        return result.stdout

    def test_complete_workflow_views_search_and_summary(self):
        output = self.run_app([
            "1", "Rahul Sharma", "9876543210",
            "2", "D001", "5000",
            "4", "Amit Kumar", "9876501234", "Food", "Monthly ration kit",
            "3", "Food", "Monthly ration kit", "B001", "1000",
            "5", "6", "7", "8",
            "9", "T001",
            "9", "E001",
            "10", "11"
        ])
        for expected in [
            "Donor ID: D001", "Transaction ID: T001",
            "Beneficiary ID: B001", "Expense ID: E001",
            "Rahul Sharma", "Amit Kumar",
            "Donation transaction found:", "Expense record found:",
            "Rs. 5000.00", "Rs. 1000.00", "Rs. 4000.00",
            "Food : Rs. 1000.00"
        ]:
            self.assertIn(expected, output)

        for filename in ["donors.csv", "donations.csv", "expenses.csv", "beneficiaries.csv"]:
            self.assertTrue((self.test_dir / filename).exists(), msg=filename + " was not created")

        with open(self.test_dir / "donations.csv", newline="", encoding="utf-8") as file:
            self.assertEqual(len(list(csv.DictReader(file))), 1)
        with open(self.test_dir / "expenses.csv", newline="", encoding="utf-8") as file:
            self.assertEqual(len(list(csv.DictReader(file))), 1)

    def test_data_remains_after_restart(self):
        self.run_app(["1", "Neha Test", "9876543210", "11"])
        output = self.run_app(["5", "11"])
        self.assertIn("Neha Test", output)

    def test_invalid_inputs_and_unknown_donor_are_rejected(self):
        output = self.run_app([
            "1", "", "Test Donor", "123", "9876543210",
            "2", "D999",
            "2", "D001", "abc", "0", "-5", "nan", "inf", "100",
            "99", "11"
        ])
        for expected in [
            "This field cannot be empty", "Invalid phone number",
            "Donor ID not found", "Invalid amount",
            "Amount must be a finite number greater than zero",
            "Transaction ID: T001", "Invalid choice"
        ]:
            self.assertIn(expected, output)

        with open(self.test_dir / "donations.csv", newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Amount"], "100.00")

    def test_unknown_beneficiary_expense_is_not_saved(self):
        output = self.run_app(["3", "Food", "Ration", "B999", "11"])
        self.assertIn("Beneficiary ID not found", output)
        with open(self.test_dir / "expenses.csv", newline="", encoding="utf-8") as file:
            self.assertEqual(len(list(csv.DictReader(file))), 0)

    def test_ids_increment_without_overwriting_existing_records(self):
        output = self.run_app([
            "1", "First Donor", "9876543210",
            "1", "Second Donor", "9876501234",
            "2", "D002", "250",
            "11"
        ])
        for expected in ["Donor ID: D001", "Donor ID: D002", "Transaction ID: T001"]:
            self.assertIn(expected, output)
        with open(self.test_dir / "donors.csv", newline="", encoding="utf-8") as file:
            donors = list(csv.DictReader(file))
        self.assertEqual([row["Donor ID"] for row in donors], ["D001", "D002"])

    def test_end_of_input_exits_cleanly(self):
        output = self.run_app([])
        self.assertIn("No further input received. Exiting DonationTrack.", output)

    def test_csv_files_are_created_beside_script_not_current_terminal_folder(self):
        launch_folder = self.test_dir / "different_terminal_folder"
        launch_folder.mkdir()
        output = self.run_app(["11"], working_directory=launch_folder)
        self.assertIn("Thank you for using DonationTrack!", output)
        for filename in ["donors.csv", "donations.csv", "expenses.csv", "beneficiaries.csv"]:
            self.assertTrue((self.test_dir / filename).exists(), msg=f"{filename} not beside main.py")
            self.assertFalse((launch_folder / filename).exists(), msg=f"{filename} unexpectedly in terminal folder")


    def test_summary_rejects_non_finite_amount_in_csv(self):
        # Create CSV headers, then simulate a manually corrupted CSV row.
        self.run_app(["11"])
        with open(self.test_dir / "donations.csv", "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=[
                "Transaction ID", "Donor ID", "Donor Name", "Amount", "Date"
            ])
            writer.writerow({
                "Transaction ID": "T001",
                "Donor ID": "D001",
                "Donor Name": "Test Donor",
                "Amount": "nan",
                "Date": "20-11-2026"
            })

        output = self.run_app(["10", "11"])
        self.assertIn("Some saved amount data is invalid", output)
        self.assertNotIn("Remaining balance:", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
