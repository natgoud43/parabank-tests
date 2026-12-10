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
- **Its own server in CI.** Each CI job starts a private Parabank from the official Docker image, waits until it answers, and seeds known demo data, so results never depend on the shared public site.
- **One address setting.** All tests read the server address from base_url (the public site by default, localhost in CI).
- **Both layers read at the same moment.** Cross-checks call the API inside the test, right before checking the UI, so data changes on the shared server don't cause false failures.
- **Test data comes from the API.** No hard-coded account ids: tests ask the API for a real account first, because accounts on the demo server come and go.
- **Exact for values, contains for containers.** Single values (an account id or type) are checked exactly; page sections are checked with "contains".
- **Same tests, any browser.** Browser settings come from the command line, not the code. CI runs headless with the Chrome preinstalled on Ubuntu, so a full run takes about 30 seconds.
- **Page objects.** Each page has a class in `pages/` that holds its locators and actions (`LoginPage`, `OverviewPage`, `AccountDetailsPage`). Tests press their buttons and do all the asserting, so a change on the website is fixed in one place.
- **Act in one layer, verify in the other.** UI actions are confirmed through the API, and API actions through the database, so no layer grades itself.
- **Tests start where they need to.** An overview fixture logs in through LoginPage, so only the login tests log in by hand.
- **Its own test user.** Each run registers a fresh customer once (session fixture), and tests that need money create their own accounts through the API, so every test passes alone and in any order.
- **Unique markers to find your own data.** Each bill payment uses a unique payee name, so the test can find exactly its own transaction among all of the account's transactions.
- **Labels by what a test needs, applied automatically.** A conftest hook marks every test that needs a browser (directly or through a fixture) as `ui`, and every other test as `api`. CI runs the two labels as separate jobs. Markers are registered with `--strict-markers`, so a typo can't create a new label, and no test can end up unlabeled and silently skipped by both jobs.
- **Grouped by feature.** Tests live in one file per feature (sign-in, customer, account, payment), so a reader finds a feature's API, UI and cross-checks in one place.
- **Random amounts.** A fixture picks a random whole amount for each money test, so values vary between runs; failure messages always show the amount used.
- **Actions as data.** Deposit and withdrawal share one parametrized test; each row carries the endpoint, the message words, and the operation itself (`operator.add` / `operator.sub`).
- **Validation rules as data.** The Bill Pay validation test fills a valid form, then breaks one field per row; `BillPayPage.error(name)` builds the error locator from the id pattern `validationModel-<name>`. Error messages are always in the page (hidden), so the test checks visibility, not text.
- **The database for what the screen can't show.** DB checks don't repeat UI or API checks; they cover exact row counts, duplicates and stored values. "Nothing else was written" becomes an exact count in a narrow window: the test's own accounts and amount, counted before and after.
- **The database through the JVM.** Python reaches HSQLDB through a small Java helper (`tools/RunSql.java`) and the official JDBC driver, called by `run_sql()` with `subprocess`. The usual Python bridge (JayDeBeApi + JPype) loads a native DLL that Windows Smart App Control blocks; the signed Java runtime works without weakening the machine's security. A failed query raises an error with HSQLDB's own message.
- **Same Java everywhere.** CI pins Java 21 (Temurin) with actions/setup-java, the same build used locally, so the DB tests never depend on what the CI image happens to have.
- **Strict contracts.** Schemas in `schemas.py` list every field with its type and reject extra fields (`additionalProperties: False`), so a renamed, missing or new field fails the test instead of passing silently. List schemas are built from the single-item schema, so a rule is written once and checked everywhere it applies. The schema describes what the API may send (an empty list is valid); the test checks what it needs (`assert response.json()`). Every schema was proven to fail on purpose: one red proof per branch of the loan schema, and one that caught a brace in the wrong place.
- **One journey, a money story.** The E2E test writes the expected balance of every account after every step as a formula (start − deposit − transfer − bill − down payment), reads what can change (the start balance) from the API, and names what's a rule (`OPENING_DEPOSIT`, `LOAN_AMOUNT`, `DOWN_PAYMENT`) at the top of the file with its reason. Checking after every step means a failure points to the step that broke, not just "somewhere in the journey".
- **Balances parsed in one place.** Every test that reads a balance from the UI uses `parse_balance` from `helpers.py`, which handles the minus sign, the dollar sign and thousands separators. The helper has its own tests, so if it ever breaks, `test_helpers.py` points at the cause instead of three money tests failing at once.
- **Pinned dependencies.** `requirements.txt` pins the packages the suite uses directly (pytest, requests, pytest-playwright, playwright, pytest-html, jsonschema), so every install, local or CI, runs the same versions.
- **A sidebar for the menu.** The left menu is on every page after login, so its links live in their own Sidebar class, and tests get it from a sidebar fixture that asks only for page. Tests that need a login also ask for overview.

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