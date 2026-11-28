# DonationTrack -- NGO Donation and Expense Manager

**Python CA2 Project**

DonationTrack is a menu-driven Python application for maintaining basic
NGO donation and expense records. It stores information in CSV files so
that records remain available after the program closes.

## Features

1.  Register donors and assign donor IDs (`D001`, `D002`, ...).
2.  Record donations against registered donors and generate transaction
    references (`T001`, `T002`, ...).
3.  Record NGO expenses with a category, description and optional
    beneficiary ID.
4.  Register beneficiaries and record their support category and
    details.
5.  View donor, donation, expense and beneficiary records.
6.  Search donation transaction IDs and expense IDs.
7.  Calculate total donations, total expenses, remaining balance and
    expense totals by category.
8.  Validate required text, 10-digit phone numbers, positive amounts and
    linked donor/beneficiary IDs.
9.  Handle common file and input errors.

## Technologies and Python concepts

-   Python 3
-   `csv` for reading and writing records
-   `os` for checking whether files exist
-   `datetime` for recording dates
-   `math` for checking that entered amounts are finite numbers
-   Variables, strings, numbers, lists and dictionaries
-   Functions, loops, conditional statements
-   Input validation and exception handling

## Files created automatically

Keep `main.py` in one project folder. On the first run, DonationTrack
creates:

  -----------------------------------------------------------------------
  File                                Purpose
  ----------------------------------- -----------------------------------
  `donors.csv`                        Donor ID, name and phone

  `donations.csv`                     Transaction ID, donor, amount and
                                      date

  `expenses.csv`                      Expense ID, category, description,
                                      amount, beneficiary and date

  `beneficiaries.csv`                 Beneficiary ID, name, phone,
                                      support category and details
  -----------------------------------------------------------------------

Do not rename or move these CSV files while using the project. They
should remain in the same folder as `main.py`.

## How to run

1.  Create a folder named `DonationTrack`.
2.  Save the Python program inside it as `main.py`.
3.  Open the folder in Visual Studio Code.
4.  Open **Terminal → New Terminal**.
5.  Run:

``` bash
python main.py
```

If that command is not recognized on Windows, try:

``` bash
py main.py
```

The menu appears in the VS Code terminal. Enter a menu number and follow
the prompts. The output does not run in the browser.

## Suggested demonstration data

Use fictional test details, not real people's private information.

-   Donor: Rahul Sharma, phone `9876543210`
-   Donation: `5000`
-   Beneficiary: Amit Kumar, phone `9876501234`
-   Support category: `Food`
-   Support details: `Monthly ration kit`
-   Expense category: `Food`
-   Expense description: `Monthly ration kit`
-   Beneficiary ID: `B001`
-   Expense amount: `1000`

If the CSV files are empty before this test, the expected IDs are
`D001`, `T001`, `B001` and `E001`.

## Expected financial summary for the sample

  Item                  Expected value
  ------------------- ----------------
  Total donations          Rs. 5000.00
  Total expenses           Rs. 1000.00
  Remaining balance        Rs. 4000.00
  Food expenses            Rs. 1000.00

Formula:

`Remaining balance = Total donations - Total expenses`

## Menu

1.  Register Donor
2.  Record Donation
3.  Record Expense
4.  Register Beneficiary
5.  View Donors
6.  View Donations
7.  View Expenses
8.  View Beneficiaries
9.  Search Transaction
10. Financial Summary
11. Exit

## Important notes and limitations

-   This is an educational, local, single-user project, not a production
    NGO accounting system.
-   CSV files are plain text. Do not store real sensitive donor or
    beneficiary information in a public GitHub repository.
-   The application validates basic input but does not authenticate
    users, manage roles, issue tax receipts, or connect to a
    bank/payment gateway.
-   A negative balance means recorded expenses are greater than recorded
    donations; it is shown rather than blocked.
-   The program's financial category breakdown is based on **expense
    categories**. Donations are totaled overall.

## Project verification

A clean-folder command-line test was run against the current `main.py`.
It verified donor registration, donation recording, beneficiary
registration, expense recording, transaction search, viewing all four
record types, financial summary, CSV creation, input validation and
persistence after restarting the program.

This verifies the tested copy in the development environment. Run the
same checks on your own laptop before submitting.


## Automated testing (recommended)

The project pack also contains `test_donationtrack.py`. Keep it in the same folder as `main.py`, then run:

```bash
python test_donationtrack.py
```

The test script copies `main.py` into temporary folders and checks the donor/donation/beneficiary/expense workflow, all four view options, donation and expense searches, financial totals, persistence after restart, ID sequencing, rejection of invalid input, and graceful exit if terminal input ends unexpectedly. It does not overwrite the CSV files in your actual project folder. A successful run displays eight tests ending in `OK`.

## Money input validation

Amounts must be greater than zero and must be finite numbers. Inputs such as text, zero, negative values, `nan` and `inf` are rejected. If the terminal input is interrupted or ends unexpectedly at the menu, the program exits with a message instead of showing a traceback.


## Reliable CSV file location

DonationTrack now builds each CSV path from the location of `main.py`. This means the four data files are saved beside the Python program even if you launch it while the terminal is currently in another folder.


## Latest CSV integrity check (20 November 2026)

The financial summary also checks amounts already stored in the CSV files. If a CSV is manually edited and contains an invalid value such as `nan`, `inf`, zero or a negative amount, the summary reports invalid saved amount data instead of displaying a misleading total.

The automated test suite contains eight tests. It includes a test that inserts `nan` into a temporary donations CSV and confirms that the financial summary rejects it. The test uses a temporary copy and does not change your project records.
