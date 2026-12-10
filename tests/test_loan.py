import pytest
from playwright.sync_api import expect
from pages.request_loan_page import RequestLoanPage
from helpers import get_balance
from jsonschema import validate
from schemas import LOAN_RESPONSE_SCHEMA

def test_request_loan_creates_new_account(api, api_base_url, first_account, test_user, overview, sidebar, loan_amount, page):
    customer_id = test_user["customer_id"]
    account_id = first_account["id"]
    sidebar.go_to_request_loan()
    loan_page = RequestLoanPage(page)
    expect(loan_page.heading).to_be_visible()
    loan_page.request_loan(loan_amount, "50", account_id)
    expect(loan_page.success_heading).to_be_visible()
    expect(loan_page.status).to_have_text("Approved")
    expect(loan_page.new_account).not_to_be_empty()
    new_account_id = loan_page.new_account.inner_text()
    response = api.get(f"{api_base_url}/accounts/{new_account_id}")
    assert response.status_code == 200
    loan_account = response.json()
    assert loan_account["type"] == "LOAN"
    assert loan_account["balance"] == pytest.approx(loan_amount)
    assert loan_account["customerId"] == customer_id

@pytest.mark.parametrize("offset, result",[
    (-1, True),
    pytest.param(+1, False, marks=pytest.mark.xfail(reason="Parabank rounds funds/loan to 3 decimals, so it approves up to ~19.95%", strict =True))
], ids = ["below-20-percent", "above-20-percent"])
def test_loan_is_approved_only_below_20_percent_of_funds(fresh_user, api, api_base_url, first_account_fresh, offset, result):
    customer_id = fresh_user["customer_id"]
    account_id = first_account_fresh["id"]
    balance = get_balance(api, api_base_url, account_id)
    boundary = balance / 0.20
    response = api.post(f"{api_base_url}/requestLoan", params={
        "customerId": customer_id,
        "amount": boundary + offset,
        "downPayment": 50,
        "fromAccountId": account_id
    })
    assert response.status_code == 200
    response_result = response.json()["approved"]
    assert response_result == result

# Characterization: Parabank rounds funds/loan to 3 decimals,
# so the real approval edge is at 19.95%, not 20%.
@pytest.mark.parametrize("offset, result",[
    (-0.01, True),
    (+0.01, False)
], ids = ["just-below-edge", "just-above-edge"])
def test_actual_loan_approval_edge(fresh_user, api, api_base_url, first_account_fresh, offset, result):
    customer_id = fresh_user["customer_id"]
    account_id = first_account_fresh["id"]
    balance = get_balance(api, api_base_url, account_id)
    boundary = balance / 0.1995
    response = api.post(f"{api_base_url}/requestLoan", params={
        "customerId": customer_id,
        "amount": boundary + offset,
        "downPayment": 50,
        "fromAccountId": account_id
    })
    assert response.status_code == 200
    validate(instance= response.json(), schema= LOAN_RESPONSE_SCHEMA)
    response_result = response.json()["approved"]
    assert response_result == result






    


