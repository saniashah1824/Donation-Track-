# DonationTrack - NGO Donation and Expense Manager
# CA2 Python Project
# Data is stored permanently in CSV files in the same folder as this program.

import csv
import os
import math
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DONORS_FILE = os.path.join(BASE_DIR, "donors.csv")
DONATIONS_FILE = os.path.join(BASE_DIR, "donations.csv")
EXPENSES_FILE = os.path.join(BASE_DIR, "expenses.csv")
BENEFICIARIES_FILE = os.path.join(BASE_DIR, "beneficiaries.csv")

DONOR_FIELDS = ["Donor ID", "Name", "Phone"]
DONATION_FIELDS = ["Transaction ID", "Donor ID", "Donor Name", "Amount", "Date"]
EXPENSE_FIELDS = ["Expense ID", "Category", "Description", "Amount", "Beneficiary ID", "Date"]
BENEFICIARY_FIELDS = ["Beneficiary ID", "Name", "Phone", "Support Category", "Details", "Date"]


def initialize_files():
    """Create each CSV file with its header if it does not already exist."""
    file_fields = {
        DONORS_FILE: DONOR_FIELDS,
        DONATIONS_FILE: DONATION_FIELDS,
        EXPENSES_FILE: EXPENSE_FIELDS,
        BENEFICIARIES_FILE: BENEFICIARY_FIELDS
    }

    for filename, fields in file_fields.items():
        try:
            if not os.path.exists(filename) or os.path.getsize(filename) == 0:
                with open(filename, "w", newline="", encoding="utf-8") as file:
                    writer = csv.writer(file)
                    writer.writerow(fields)
            else:
                # Upgrade older CSV headers while retaining values for matching column names.
                with open(filename, "r", newline="", encoding="utf-8") as file:
                    reader = csv.DictReader(file)
                    old_fields = reader.fieldnames or []
                    old_records = list(reader)

                if old_fields != fields:
                    with open(filename, "w", newline="", encoding="utf-8") as file:
                        writer = csv.DictWriter(file, fieldnames=fields)
                        writer.writeheader()
                        for old_record in old_records:
                            upgraded_record = {
                                field: old_record.get(field, "") for field in fields
                            }
                            writer.writerow(upgraded_record)
        except (OSError, csv.Error) as error:
            print("Error preparing", filename, "-", error)


def read_records(filename):
    """Read all rows from a CSV file and return them as a list of dictionaries."""
    try:
        with open(filename, "r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except FileNotFoundError:
        print("File not found:", filename)
        return []
    except (OSError, csv.Error) as error:
        print("Could not read", filename, "-", error)
        return []


def save_record(filename, fields, record):
    """Append one record to a CSV file."""
    try:
        file_is_empty = not os.path.exists(filename) or os.path.getsize(filename) == 0
        with open(filename, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            if file_is_empty:
                writer.writeheader()
            writer.writerow(record)
        return True
    except (OSError, csv.Error) as error:
        print("Could not save the record:", error)
        return False


def next_id(filename, id_field, prefix):
    """Generate the next ID based on the largest existing numeric ID."""
    records = read_records(filename)
    largest_number = 0

    for record in records:
        value = record.get(id_field, "")
        if value.startswith(prefix) and value[len(prefix):].isdigit():
            largest_number = max(largest_number, int(value[len(prefix):]))

    return prefix + str(largest_number + 1).zfill(3)


def get_non_empty(prompt):
    """Keep asking until the user enters non-empty text."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


def get_phone():
    """Get a valid 10-digit phone number."""
    while True:
        phone = input("Enter 10-digit phone number: ").strip()
        if phone.isdigit() and len(phone) == 10:
            return phone
        print("Invalid phone number. Enter exactly 10 digits.")


def get_amount(prompt):
    """Get a positive numeric amount."""
    while True:
        try:
            amount = float(input(prompt).strip())
            if math.isfinite(amount) and amount > 0:
                return round(amount, 2)
            print("Amount must be a finite number greater than zero.")
        except ValueError:
            print("Invalid amount. Please enter numbers only.")
        except (EOFError, KeyboardInterrupt):
            raise


def today():
    return datetime.now().strftime("%d-%m-%Y")


def add_donor():
    print("\n--- DONOR REGISTRATION ---")
    donor_id = next_id(DONORS_FILE, "Donor ID", "D")
    name = get_non_empty("Enter donor name: ")
    phone = get_phone()

    record = {"Donor ID": donor_id, "Name": name, "Phone": phone}
    if save_record(DONORS_FILE, DONOR_FIELDS, record):
        print("Donor registered successfully. Donor ID:", donor_id)


def record_donation():
    print("\n--- RECORD DONATION ---")
    donors = read_records(DONORS_FILE)
    if not donors:
        print("No donors registered yet. Please register a donor first.")
        return

    donor_id = get_non_empty("Enter donor ID: ").upper()
    donor = next((d for d in donors if d["Donor ID"].upper() == donor_id), None)

    if donor is None:
        print("Donor ID not found. Please register the donor first.")
        return

    amount = get_amount("Enter donation amount (Rs.): ")
    transaction_id = next_id(DONATIONS_FILE, "Transaction ID", "T")

    record = {
        "Transaction ID": transaction_id,
        "Donor ID": donor["Donor ID"],
        "Donor Name": donor["Name"],
        "Amount": f"{amount:.2f}",
        "Date": today()
    }

    if save_record(DONATIONS_FILE, DONATION_FIELDS, record):
        print("Donation recorded successfully.")
        print("Transaction ID:", transaction_id)
        print("Donor:", donor["Name"])
        print("Amount: Rs.", f"{amount:.2f}")


def record_expense():
    print("\n--- RECORD NGO EXPENSE ---")
    category = get_non_empty("Enter expense category (Food/Education/Medical/etc.): ")
    description = get_non_empty("Enter expense description: ")

    beneficiaries = read_records(BENEFICIARIES_FILE)
    beneficiary_id = input("Enter beneficiary ID (or press Enter if not linked): ").strip().upper()

    if beneficiary_id:
        found = any(b["Beneficiary ID"].upper() == beneficiary_id for b in beneficiaries)
        if not found:
            print("Beneficiary ID not found. Expense was not saved.")
            return

    amount = get_amount("Enter expense amount (Rs.): ")
    expense_id = next_id(EXPENSES_FILE, "Expense ID", "E")

    record = {
        "Expense ID": expense_id,
        "Category": category.title(),
        "Description": description,
        "Amount": f"{amount:.2f}",
        "Beneficiary ID": beneficiary_id if beneficiary_id else "N/A",
        "Date": today()
    }

    if save_record(EXPENSES_FILE, EXPENSE_FIELDS, record):
        print("Expense recorded successfully. Expense ID:", expense_id)


def add_beneficiary():
    print("\n--- BENEFICIARY REGISTRATION ---")
    beneficiary_id = next_id(BENEFICIARIES_FILE, "Beneficiary ID", "B")
    name = get_non_empty("Enter beneficiary name: ")
    phone = get_phone()
    support_category = get_non_empty("Enter support category (Food/Education/Medical/etc.): ")
    details = get_non_empty("Enter brief support details: ")

    record = {
        "Beneficiary ID": beneficiary_id,
        "Name": name,
        "Phone": phone,
        "Support Category": support_category.title(),
        "Details": details,
        "Date": today()
    }

    if save_record(BENEFICIARIES_FILE, BENEFICIARY_FIELDS, record):
        print("Beneficiary registered successfully. Beneficiary ID:", beneficiary_id)


def display_records(title, filename, fields):
    print("\n---", title, "---")
    records = read_records(filename)

    if not records:
        print("No records found.")
        return

    print("-" * 105)
    print(" | ".join(fields))
    print("-" * 105)

    for record in records:
        print(" | ".join(record.get(field, "") for field in fields))

    print("-" * 105)


def view_donors():
    display_records("ALL DONORS", DONORS_FILE, DONOR_FIELDS)


def view_donations():
    display_records("ALL DONATIONS", DONATIONS_FILE, DONATION_FIELDS)


def view_expenses():
    display_records("ALL EXPENSES", EXPENSES_FILE, EXPENSE_FIELDS)


def view_beneficiaries():
    display_records("ALL BENEFICIARIES", BENEFICIARIES_FILE, BENEFICIARY_FIELDS)


def search_transaction():
    print("\n--- SEARCH TRANSACTION ---")
    search_id = get_non_empty("Enter transaction ID (for example T001) or expense ID (E001): ").upper()

    donations = read_records(DONATIONS_FILE)
    expenses = read_records(EXPENSES_FILE)
    found = False

    for record in donations:
        if record["Transaction ID"].upper() == search_id:
            print("Donation transaction found:")
            for key, value in record.items():
                print(key + ":", value)
            found = True

    for record in expenses:
        if record["Expense ID"].upper() == search_id:
            print("Expense record found:")
            for key, value in record.items():
                print(key + ":", value)
            found = True

    if not found:
        print("No matching transaction or expense ID found.")


def financial_summary():
    print("\n--- FINANCIAL SUMMARY ---")
    donations = read_records(DONATIONS_FILE)
    expenses = read_records(EXPENSES_FILE)

    try:
        donation_amounts = [float(row["Amount"]) for row in donations]
        expense_amounts = [float(row["Amount"]) for row in expenses]

        # Validate saved CSV values too, in case a file was edited manually.
        all_amounts = donation_amounts + expense_amounts
        if any(not math.isfinite(amount) or amount <= 0 for amount in all_amounts):
            raise ValueError("Saved amounts must be finite positive numbers.")

        total_donations = sum(donation_amounts)
        total_expenses = sum(expense_amounts)
    except (ValueError, KeyError):
        print("Some saved amount data is invalid. Please check the CSV files.")
        return

    balance = total_donations - total_expenses

    print("Total donations : Rs.", f"{total_donations:.2f}")
    print("Total expenses  : Rs.", f"{total_expenses:.2f}")
    print("Remaining balance: Rs.", f"{balance:.2f}")

    print("\nExpenses by category:")
    if not expenses:
        print("No expenses recorded.")
        return

    category_totals = {}
    for row, amount in zip(expenses, expense_amounts):
        category = row["Category"]
        category_totals[category] = category_totals.get(category, 0) + amount

    for category, total in sorted(category_totals.items()):
        print(category, ": Rs.", f"{total:.2f}")


def main_menu():
    while True:
        print("\n" + "=" * 48)
        print("                 DONATIONTRACK")
        print("        NGO DONATION AND EXPENSE MANAGER")
        print("=" * 48)
        print("1.  Register Donor")
        print("2.  Record Donation")
        print("3.  Record Expense")
        print("4.  Register Beneficiary")
        print("5.  View Donors")
        print("6.  View Donations")
        print("7.  View Expenses")
        print("8.  View Beneficiaries")
        print("9.  Search Transaction")
        print("10. Financial Summary")
        print("11. Exit")
        print("=" * 48)

        try:
            choice = input("Enter your choice (1-11): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nNo further input received. Exiting DonationTrack.")
            break

        try:
            if choice == "1":
                add_donor()
            elif choice == "2":
                record_donation()
            elif choice == "3":
                record_expense()
            elif choice == "4":
                add_beneficiary()
            elif choice == "5":
                view_donors()
            elif choice == "6":
                view_donations()
            elif choice == "7":
                view_expenses()
            elif choice == "8":
                view_beneficiaries()
            elif choice == "9":
                search_transaction()
            elif choice == "10":
                financial_summary()
            elif choice == "11":
                print("Thank you for using DonationTrack!")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 11.")
        except (KeyboardInterrupt, EOFError):
            print("\nInput cancelled. Returning to the main menu.")


if __name__ == "__main__":
    initialize_files()
    main_menu()
