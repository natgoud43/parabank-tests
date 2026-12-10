# Parabank Tests
![Parabank tests suite](https://github.com/natgoud43/parabank-tests/actions/workflows/tests.yml/badge.svg)

Pytest tests for the [Parabank](https://parabank.parasoft.com) demo bank, on three layers: the **REST API** (requests), the **web UI** (Playwright) and the **database** (SQL on Parabank's HSQLDB), plus **cross-checks** that compare them.

## What the suite checks

### Sign-in

| Check | API | UI | DB | Cross-check |
| --- | :-: | :-: | :-: | :-: |
| A valid login shows Accounts Overview | | ✅ | | |
| Logout returns to the login page | | ✅ | | |
| Invalid credentials show the right error (wrong password, unknown user, empty fields) | | ✅ | | |
| Registering a new customer shows a personal welcome | | ✅ | | |

### Customer

| Check | API | UI | DB | Cross-check |
| --- | :-: | :-: | :-: | :-: |
| A customer has a first and last name | ✅ | | | |
| A customer's address has all fields | ✅ | | | |
| Unknown and invalid customer ids return the expected errors | ✅ | | | |
| The greeting shows the customer's name from the API | ✅ | ✅ | | ✅ |
| A profile update made in the UI is saved: the API returns the new first and last name | ✅ | ✅ | | ✅ |
| After a profile update, the greeting shows the new name (known issue, see below) | | ✅ | | |

### Accounts

| Check | API | UI | DB | Cross-check |
| --- | :-: | :-: | :-: | :-: |
| Every account belongs to its customer | ✅ | | | |
| Account details follow the rules (id, customer, known type) | ✅ | | | |
| Creating an account returns a new CHECKING account in the customer's list | ✅ | | | |
| Accounts Overview shows every account the API returns | ✅ | ✅ | | ✅ |
| An account's details page shows the API's type | ✅ | ✅ | | ✅ |
| An account created via the API appears in the UI | ✅ | ✅ | | ✅ |

### Payments

| Check | API | UI | DB | Cross-check |
| --- | :-: | :-: | :-: | :-: |
| A transfer in the UI moves both balances by exactly the amount | ✅ | ✅ | | ✅ |
| A bill paid in the UI lowers the balance, and exactly one matching debit appears | ✅ | ✅ | | ✅ |
| The Bill Pay form shows the right error for each invalid input: empty fields, invalid account or amount, mismatched account numbers (13 parametrized cases) | | ✅ | | |
| A transfer via the API moves the amount between the two accounts | ✅ | | | |
| A transfer via the API writes exactly one new transaction on each account ("Funds Transfer Sent" / "Received", same amount), checked with before/after counts | ✅ | | ✅ | ✅ |
| A bill paid via the API lowers the balance, and exactly one matching debit appears | ✅ | | | |
| A deposit or withdrawal via the API updates the balance on the account's details page (parametrized) | ✅ | ✅ | | ✅ |
| Filtering transactions by amount returns only that amount, including the transfer just made | ✅ | |✅ |✅ |

### Loans

| Check | API | UI | DB | Cross-check |
| --- | :-: | :-: | :-: | :-: |
| A loan approved in the UI creates a new LOAN account: the API confirms its type, its balance equals the loan amount, and it belongs to the customer | ✅ | ✅ | | ✅ |
| A loan is approved below 20% of available funds and denied above it (the "above" case fails: known issue, see below) | ✅ | | | |
| Characterization: the real approval edge is at 19.95%, one cent below is approved and one cent above is denied; both responses match the loan contract | ✅ | | | |

### Contracts (response shapes)

| Check | API | UI | DB | Cross-check |
| --- | :-: | :-: | :-: | :-: |
| Every main GET endpoint returns its agreed shape: customer, customer's accounts, account, account's transactions (one parametrized test, 4 endpoints, on a fresh customer with a real transfer so the transactions list isn't empty) | ✅ | | | |
| A bill payment's response has exactly payee name, amount and account id, nothing more | ✅ | | | |
| A loan response depends on the outcome: approved → a new account id and no message; denied → no account id (null) and a message | ✅ | | | |
| Transactions filtered by amount have the same shape as the full transaction list | ✅ | | | |

### End-to-end journey

| Check | API | UI | DB | Cross-check |
| --- | :-: | :-: | :-: | :-: |
| A new customer's full journey keeps every balance right: register, open a second account ($100 opening deposit), transfer, pay a bill, find each transaction, and take a loan. All actions happen in the UI; after each step the balances are checked through the API, and the final Accounts Overview shows the same balances | ✅ | ✅ | ✅ | ✅ |
| The registered customer owns exactly one account, checked in the database | | ✅ | ✅ | ✅ |
| Find Transactions shows the transfer on both accounts (sent and received) and the bill payment, each found by its amount | | ✅ | | |
| The loan creates a LOAN account owned by the customer with the loan amount as its balance; the down payment leaves the requesting account | ✅ | ✅ | | ✅ |

### Helpers

| Check | API | UI | DB | Cross-check |
| --- | :-: | :-: | :-: | :-: |
| `parse_balance` turns balances as the UI shows them into numbers: `$515.50`, `-$7.50` (negative), `$1,234.00` (thousands) (parametrized) | | | | |
| `parse_balance` rejects text that isn't a balance (`ValueError`) | | | | |

## Known issues (marked xfail, strict)

- **Stale greeting after a profile update:** after updating the name in Update Contact Info, the greeting keeps the old name until the user logs in again. The update itself is saved (the API and the form show the new values), so the greeting reads a name cached at login.
- **Request Loan approves slightly above the 20% rule.**
With Loan Processor = Available Funds and Threshold = 20%, a loan should be approved only if the funds cover at least 20% of it.
Parabank rounds funds ÷ loan to 3 decimals before comparing, so it actually approves up to ~19.95%.
Example: with funds of 515.50, a loan of 2583.95 is approved, though 20% of it is 516.79.
Found by boundary testing (binary search on the amount, each try with a fresh customer).
Covered by `test_loan_is_approved_only_below_20_percent_of_funds` (xfail, strict) and `test_actual_loan_approval_edge` (pins the real edge).

## Findings

- **Passwords and SSNs are stored in the database as plain text.** `SELECT * FROM customer` returns readable passwords (`john` → `demo`) and full SSNs. Parabank is a demo app, so it's expected there; in a real bank it would be a critical security issue. Found with a DB-level query: no UI or API test could reveal it.
- Lookups of non-existent customers return 400 instead of 404; the server log shows the error handler itself failing ("An unexpected error occurred during error handling") and logging an expected "not found" as an ERROR with a stack trace.
- Stale greeting after a profile update (see Known issues).
- Characterization: Parabank rounds funds/loan to 3 decimals, so the real approval edge is at 19.95%, not 20%.
-Transaction dates are date-only. The database stores a date without time, and the API's JSON sends it as a timestamp in milliseconds that is always exactly midnight UTC (checked on transactions from different days). Same-day transactions can't be ordered by date in either layer, so tests break ties by id.
- Balances can go negative (overdraft); the UI writes them as −$7.50, with the minus before the dollar sign., that's why tests compare numbers and not formatted texts.
- Update Contact Info fills its form with the customer's data a moment after the page appears; the page object waits for that prefill before typing, otherwise the prefill overwrites the new values.

## Design notes

### Environment
- **Its own server in CI.** Each CI job starts a private Parabank in Docker, waits until it answers and seeds known demo data, so results never depend on the shared public site.
- **One address setting.** All tests read the server address from `base_url`: the public site by default, localhost in CI.
- **Same versions everywhere.** `requirements.txt` pins the packages the suite uses directly, and CI pins Java 21 (Temurin), the same build used locally.
- **Same tests, any browser.** Browser settings come from the command line, not the code; CI runs headless on Ubuntu's preinstalled Chrome.

### Test data
- **Shared user, relative checks.** Most tests share one session user (`test_user`) to avoid registering a customer per test, and its accounts carry changes between tests. So money tests read the balance first and compare the change, never an absolute value. Tests that need a known starting state (the E2E journey, the loan boundaries) register their own fresh user.
- **No hard-coded ids.** Tests ask the API for real accounts first, because accounts come and go.
- **Unique markers.** Each bill payment uses a unique payee name, so a test finds exactly its own transaction.
- **Random amounts.** Money tests use a random whole amount per run; failure messages show the amount used.

### Structure
- **Grouped by feature.** One test file per feature (sign-in, customer, account, payment, loan, contracts, E2E), with its API, UI and cross-checks together.
- **Labels by what a test needs.** A conftest hook marks every test that needs a browser as `ui`, and every other one as `api`; CI runs them as separate jobs. `--strict-markers` stops typos from creating new labels.
- **Page objects.** Each page has a class in `pages/` with its locators and actions. Page objects may wait for readiness; tests do all the checking. The left menu, present on every page after login, has its own `Sidebar` class. An `overview` fixture logs in, so only the login tests log in by hand.
- **Helpers with their own tests.** Shared logic lives in `helpers.py`; for example, every UI balance goes through `parse_balance` (minus sign, dollar sign, thousands), which `test_helpers.py` tests directly.

### How the tests check
- **Act in one layer, verify in another.** UI actions are confirmed through the API, API actions through the database, so no layer grades itself. Cross-checks read both layers at the same moment.
- **Exact for values, contains for containers.** Single values are checked exactly; page sections with "contains".
- **Cases as data.** Parametrized tests carry the varying part in each row: deposit vs withdrawal (endpoint, message, `operator.add`/`sub`), Bill Pay validation (one broken field per row).
- **The database for what the screen can't show.** DB checks cover exact row counts and stored values, counted before and after. Python reaches HSQLDB through a small Java helper (`tools/RunSql.java`), because the usual Python bridge loads a DLL that Windows Smart App Control blocks.
- **Strict contracts.** Schemas list every field with its type and reject extra fields; list schemas reuse the single-item schema. The schema says what the API may send; the test says what it needs. Every schema was proven to fail on purpose.
- **One journey, a money story.** The E2E test writes each account's expected balance after every step as a formula, reads the start balance from the API, names the rules at the top of the file, and checks after every step, so a failure points at the step that broke.

## Project structure

```
parabank-tests/
├── .github/workflows/tests.yml    # two CI jobs (api, ui), each with its own Parabank in Docker
├── README.md
├── pytest.ini                     # base_url, markers, --strict-markers
├── requirements.txt
├── drivers/
│   └── hsqldb-2.7.4.jar           # HSQLDB JDBC driver
├── tools/
│   └── RunSql.java                # runs one SQL query, prints rows (tab-separated)
├── sql/
│   └── explore.sql                # exploration queries against Parabank's database
└── tests/
    ├── conftest.py                # fixtures (api session, test_user, accounts, overview) + auto-labeling hook
    ├── helpers.py                 # get_balance, find_transactions, run_sql
    ├── schemas.py                 # API schemas
    ├── pages/                     # page objects: locators and actions, page objects may wait for readiness; tests do all the checking"
    │   ├── account_details_page.py
    │   ├── bill_pay_page.py
    │   ├── find_transactions.py
    │   ├── login_page.py
    │   ├── open_new_account_page.py
    │   ├── overview_page.py
    │   ├── register_page.py
    │   ├── request_loan_page.py
    │   ├── transfer_funds_page.py
    │   └── update_contact_info_page.py
    ├── test_sign_in.py                                 # login, wrong logins, logout, register
    ├── test_contracts.py                               # one parametrized test: response shape of every main GET endpoint
    ├── test_customer.py                                # name, address, unknown ids, greeting, profile update
    ├── test_test_e2e_new_customer_banking_journey.py   # one test walks a new customer through the whole bank and checks every step in another layer
    ├── test_helpers.py                                 # unit tests for helpers (no server needed)
    ├── test_account.py                                 # account rules, create, UI account checks
    ├── test_payment.py                                 # transfer, bill pay, bill pay validation, deposit/withdraw, transactions, DB checks
    └── test_loan.py                                    # request loan creates new account; loan boundaries
```

## How to run

> **Note about the public site:** parabank.parasoft.com is shared and sometimes unstable. Wrong-credential logins occasionally return "An internal error has occurred", and the site may block automated browsers. For reliable results, run against the Docker image (see "Run locally with Docker").

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt

python -m pytest                              # everything, headless
python -m pytest -m api                       # API (and DB) tests only
python -m pytest -m ui --headed --slowmo 500  # UI tests, watch the browser
```

On Windows with Smart App Control, add `--browser-channel chrome` to use the installed, signed Chrome.

The database tests also need **Java 11 or newer** on `PATH` (tested with Java 21, Eclipse Temurin), and the database port open (see below).

## Run locally with Docker (recommended)

The public Parabank site sometimes blocks automated browsers, so run a private copy. Port 9001 is Parabank's database (HSQLDB), needed by the DB tests:

```
docker run -d --name parabank -p 8080:8080 -p 9001:9001 parasoft/parabank
curl -X POST http://localhost:8080/parabank/services/bank/initializeDB
python -m pytest --base-url http://localhost:8080/parabank/
```

If port 8080 is already taken on your machine, map another one (for example `-p 8081:8080`) and use it in both URLs.

To look at the database by hand, connect a SQL client (for example DBeaver, "HSQLDB Server") to `jdbc:hsqldb:hsql://localhost:9001/parabank`, user `sa`, empty password.