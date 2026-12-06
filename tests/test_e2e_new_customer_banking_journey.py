from playwright.sync_api import Page, expect
from pages.bill_pay_page import BillPayPage
from pages.transfer_funds_page import TransferFundsPage
from pages.request_loan_page import RequestLoanPage
from pages.register_page import RegisterPage
from pages.overview_page import OverviewPage
from pages.open_new_account_page import OpenNewAccountPage
from pages.find_transactions_page import FindTransactionsPage
import pytest, uuid
from helpers import get_balance, run_sql

OPENING_DEPOSIT = 100 # "A minimum of $100.00 must be deposited" (Open New Account page)
LOAN_AMOUNT = 500 # Loan is approved only if the funds cover at least 20% of it (worst case ~216 left, ×5 > 500)
DOWN_PAYMENT = 50 # Downpayment is withdrawn from the account that requested the loan

def test_e2e_new_customer_journey_balances_add_up(page, api, api_base_url, amount):
    username = f"e2e_{uuid.uuid4().hex[:6]}"
    password = "Test123456"
    register_page = RegisterPage(page)
    register_page.open()
    register_page.register(username, password)
    expect(register_page.welcome_heading).to_contain_text(f"Welcome {username}")
    page.get_by_role("link", name="Accounts Overview").click()
    overview_page = OverviewPage(page)
    first_account_id = int(overview_page.account_ids()[0])
    row = run_sql(f"SELECT a.id, c.id "
        "FROM account a "
        "JOIN customer c ON c.id = a.customer_id "
        f"WHERE c.username = '{username}';")
    assert len(row) == 1
    account_id = int(row[0][0])
    customer_id = int(row[0][1])
    assert account_id == first_account_id
    start = get_balance(api, api_base_url, account_id)
    overview_page.go_to_open_new_account()
    open_page = OpenNewAccountPage(page)
    open_page.open_new_account(account_id)
    expect(open_page.success_heading).to_be_visible()
    second_account_id = int(open_page.new_account.inner_text())
    assert get_balance(api, api_base_url, first_account_id) == pytest.approx(start - OPENING_DEPOSIT)
    assert get_balance(api, api_base_url, second_account_id) == pytest.approx(OPENING_DEPOSIT)
    new_account = api.get(f"{api_base_url}/accounts/{second_account_id}").json()
    assert new_account["type"] == "CHECKING"
    assert new_account["customerId"] == customer_id

    overview_page.go_to_transfer_funds()
    transfer_page = TransferFundsPage(page)
    transfer_page.transfer(amount, first_account_id, second_account_id)
    expect(transfer_page.heading_complete).to_be_visible()
    assert get_balance(api, api_base_url, first_account_id) == pytest.approx(start - OPENING_DEPOSIT - amount)
    assert get_balance(api, api_base_url, second_account_id) == pytest.approx(OPENING_DEPOSIT + amount)
    overview_page.go_to_bill_pay()
    bill_page = BillPayPage(page)
    bill_amount = amount + 1
    bill_page.pay_bill("General Bank", bill_amount, first_account_id)
    expect(bill_page.success_heading).to_be_visible()
    first_balance_before_loan = get_balance(api, api_base_url, first_account_id)
    second_balance_before_loan = get_balance(api, api_base_url, second_account_id)
    assert first_balance_before_loan == pytest.approx(start - OPENING_DEPOSIT - amount - bill_amount)
    assert second_balance_before_loan == pytest.approx(OPENING_DEPOSIT + amount)

    overview_page.go_to_find_transactions()
    find_page = FindTransactionsPage(page)
    expect(find_page.heading).to_be_visible()
    find_page.find_by_amount(first_account_id, amount)
    expect(find_page.transfer_sent).to_be_visible()
    overview_page.go_to_find_transactions()
    find_page = FindTransactionsPage(page)
    expect(find_page.heading).to_be_visible()
    find_page.find_by_amount(second_account_id, amount)
    expect(find_page.transfer_received).to_be_visible()
    overview_page.go_to_find_transactions()
    find_page = FindTransactionsPage(page)
    find_page.find_by_amount(first_account_id, bill_amount)
    expect(find_page.bill_pay).to_be_visible()

    overview_page.go_to_request_loan()
    loan_page = RequestLoanPage(page)
    loan_page.request_loan(LOAN_AMOUNT, DOWN_PAYMENT, first_account_id)
    expect(loan_page.success_heading).to_be_visible()
    new_account_id = loan_page.new_account.inner_text()
    first_after_loan = get_balance(api, api_base_url, first_account_id)
    second_after_loan = get_balance(api, api_base_url, second_account_id)
    assert first_after_loan == pytest.approx(first_balance_before_loan - DOWN_PAYMENT)
    assert second_after_loan == pytest.approx(second_balance_before_loan)
    response = api.get(f"{api_base_url}/accounts/{new_account_id}")
    assert response.status_code == 200
    loan_account = response.json()
    assert loan_account["type"] == "LOAN"
    assert loan_account["balance"] == pytest.approx(LOAN_AMOUNT)
    assert loan_account["customerId"] == customer_id

    overview_page.go_to_accounts_overview()
    text_first = overview_page.balance_of(first_account_id).inner_text()
    assert float(text_first.replace("$", "")) == pytest.approx(first_after_loan)
    text_second = overview_page.balance_of(second_account_id).inner_text() 
    assert float(text_second.replace("$", "")) == pytest.approx(second_after_loan)
    text_loan = overview_page.balance_of(new_account_id).inner_text()
    assert float(text_loan.replace("$", "")) == pytest.approx(LOAN_AMOUNT)


















