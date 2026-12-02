from playwright.sync_api import Page, expect
from pages.bill_pay_page import BillPayPage
from pages.transfer_funds_page import TransferFundsPage
from pages.account_details_page import AccountDetailsPage
import pytest, uuid, operator, subprocess
from helpers import get_balance, find_transactions, run_sql
from jsonschema import validate
from schemas import TRANSACTIONS_SCHEMA, BILL_PAY_RESULT, ACCOUNT_SCHEMA, CUSTOMER_ACCOUNT_SCHEMA

def test_transfer_in_ui_moves_balances_in_api(overview, page, api, api_base_url, test_user, existing_account_id, second_account_id, amount):
    customer_id = test_user["customer_id"]
    response = api.get(f"{api_base_url}/customers/{customer_id}/accounts/")
    assert response.status_code == 200
    body = response.json()
    assert body
    account_from = existing_account_id
    account_from_balance = get_balance(api, api_base_url, account_from)
    account_to = second_account_id
    account_to_balance = get_balance(api, api_base_url, account_to)
    overview.go_to_transfer_funds()
    transfer_page = TransferFundsPage(page)
    transfer_page.transfer(amount, account_from, account_to)
    expect(transfer_page.heading_complete).to_be_visible()
    expect(transfer_page.result_from_account).to_have_text(str(account_from))
    expect (transfer_page.result_to_account).to_have_text(str(account_to))
    expect (transfer_page.result_amount).to_have_text(f"${amount}.00")
    account_from_after = get_balance(api, api_base_url, account_from)
    account_to_after = get_balance(api, api_base_url, account_to)
    assert account_from_after == pytest.approx(account_from_balance - amount)
    assert account_to_after == pytest.approx(account_to_balance + amount)

def test_bill_pay_in_ui_shows_in_api(overview, page, api, api_base_url, first_account, amount):
    from_id = first_account["id"]
    balance = first_account["balance"]
    payee_name = f"name_{uuid.uuid4().hex[:5]}"
    overview.go_to_bill_pay()
    bill_pay_page = BillPayPage(page)
    bill_pay_page.pay_bill(payee_name, amount, from_id)
    expect(bill_pay_page.success_heading).to_be_visible()
    expect(bill_pay_page.result_payee_name).to_have_text(str(payee_name))
    expect(bill_pay_page.result_from_account).to_have_text(str(from_id))
    expect(bill_pay_page.result_amount).to_have_text(f"${amount:.2f}")
    account_from_after = get_balance(api, api_base_url, from_id)
    assert account_from_after == pytest.approx(balance - amount)
    mine = find_transactions(api, api_base_url, from_id, f"Bill Payment to {payee_name}")
    assert len(mine) == 1
    validate(instance= mine, schema= TRANSACTIONS_SCHEMA)
    payment = mine[0]
    assert payment["type"] == "Debit"
    assert payment["amount"] == pytest.approx(amount)

@pytest.mark.parametrize("field, value, error_name", [
    pytest.param("payee_name", "", "name", id="empty-name"),
    pytest.param("address", "", "address", id="empty-address"),
    pytest.param("city", "", "city" ,id="empty-city"),
    pytest.param("state", "", "state" ,id="empty-state"),
    pytest.param("zip", "", "zipCode" ,id="empty-zip"),
    pytest.param("phone", "", "phoneNumber" ,id="empty-phone"),
    pytest.param("payee_account", "", "account-empty" ,id="empty-account"),
    pytest.param("payee_account", "asdfr", "account-invalid" ,id="invalid-account"),
    pytest.param("verify_account", "" ,"verifyAccount-empty", id="verifyAccount-empty"),
    pytest.param("verify_account", "ashjhg", "verifyAccount-invalid" ,id="verifyAccount-invalid"),
    pytest.param("verify_account", "563437", "verifyAccount-mismatch" ,id="verifyAccount-mismatch"),
    pytest.param("amount", "", "amount-empty" ,id="amount-empty"),
    pytest.param("amount", "gdff", "amount-invalid" ,id="amount-invalid")
])
def test_bill_pay_negative_cases(page, first_account,overview, field, value, error_name):
    from_id = first_account["id"]
    payee_name = f"name_{uuid.uuid4().hex[:5]}"
    amount = 50
    overview.go_to_bill_pay()
    bill_page = BillPayPage(page)
    bill_page.pay_bill_fill_form(payee_name, amount)
    getattr(bill_page, field).fill(str(value))
    bill_page.send_payment_button.click()
    expect(bill_page.error(page,error_name)).to_be_visible()


def test_api_transfer_moves_the_amount_between_accounts(api, api_base_url, first_account, second_account_id, amount):
    from_account = first_account["id"]
    to_account = second_account_id
    from_before_balance = get_balance(api, api_base_url, from_account)
    to_before_balance = get_balance(api, api_base_url, to_account)
    response = api.post(f"{api_base_url}/transfer", params={
        "fromAccountId": from_account,
        "toAccountId": to_account,
        "amount": amount
        })
    assert response.status_code == 200
    expected = f"Successfully transferred ${amount} from account #{from_account} to account #{to_account}"
    assert response.text == expected
    assert get_balance(api, api_base_url, from_account) == pytest.approx(from_before_balance - amount)
    assert get_balance(api, api_base_url, to_account) == pytest.approx(to_before_balance + amount)

def test_api_pay_bill_moves_the_amount_from_account_and_transaction_exists(api, api_base_url, first_account, amount):
    account_id = first_account["id"]
    balance = get_balance(api, api_base_url, account_id)
    name = f"name_{uuid.uuid4().hex[:5]}"
    response = api.post(f"{api_base_url}/billpay", params={
        "accountId": account_id,
        "amount": amount
    }, json={
        "name": name,
        "address": {"street": "Street str., 77", "city":"City", "state":"State", "zipCode":"234554"},
        "phoneNumber": "098455334333",
        "accountNumber": "87658"
    })
    assert response.status_code  == 200
    payment = response.json()
    validate(instance=payment, schema=BILL_PAY_RESULT)
    assert payment["payeeName"] == name
    assert payment["amount"] == pytest.approx(amount)
    assert payment["accountId"] == account_id
    assert get_balance(api, api_base_url, account_id) == pytest.approx(balance - amount)
    mine = find_transactions(api, api_base_url, account_id, f"Bill Payment to {name}")
    assert len(mine) == 1
    assert mine[0]["type"] == "Debit"
    assert mine[0]["amount"] == pytest.approx(amount)

@pytest.mark.parametrize("kind, action, verb, prep", [
    ("deposit", operator.add, "deposited", "to"),
    ("withdraw", operator.sub, "withdrew", "from")
], ids = ["deposit", "withdraw"])
def test_api_money_movement_updates_balance_in_ui(api, api_base_url, first_account, amount, overview, page, kind, action, verb, prep):
    account_id = first_account["id"]
    balance = get_balance(api, api_base_url, account_id)
    response = api.post(f"{api_base_url}/{kind}", params={
        "accountId": account_id,
        "amount": amount
    })
    assert response.status_code == 200
    expected = f"Successfully {verb} ${amount} {prep} account #{account_id}"
    assert response.text == expected
    updated_balance = action(balance, amount)
    assert get_balance(api, api_base_url, account_id) == pytest.approx(updated_balance)
    overview.open_account(account_id)
    account_details = AccountDetailsPage(page)
    expect(account_details.account_balance).to_have_text(f"${updated_balance:.2f}")

def test_transactions_found_by_amount(api, api_base_url, first_account, second_account_id, amount):
    from_account = first_account["id"]
    to_account = second_account_id
    transfer_response = api.post(f"{api_base_url}/transfer", params={
        "fromAccountId": from_account,
        "toAccountId": to_account,
        "amount": amount
        })
    assert transfer_response.status_code == 200
    expected_transfer = f"Successfully transferred ${amount} from account #{from_account} to account #{to_account}"
    assert transfer_response.text == expected_transfer

    transaction_from_response = api.get(f"{api_base_url}/accounts/{from_account}/transactions/amount/{amount}")
    assert transaction_from_response.status_code == 200
    transaction_from = transaction_from_response.json()
    validate(instance=transaction_from, schema=TRANSACTIONS_SCHEMA)
    assert transaction_from
    for t in transaction_from:
        assert t["amount"] == pytest.approx(amount)
    assert any(t["type"] == "Debit" and t["description"] == "Funds Transfer Sent" for t in transaction_from)
    
    transaction_to_response = api.get(f"{api_base_url}/accounts/{to_account}/transactions/amount/{amount}")
    assert transaction_to_response.status_code == 200
    transaction_to = transaction_to_response.json()
    assert transaction_to
    for t in transaction_to:
        assert t["amount"] == pytest.approx(amount)
    assert any(t["type"] == "Credit" and t["description"] == "Funds Transfer Received"  for t in transaction_to)

def test_transfer_finds_creates_one_transaction_on_each_account(first_account_fresh, second_account_id, amount, api, api_base_url):
    from_id = first_account_fresh['id']
    to_id = second_account_id
    before_from_id = run_sql(f"SELECT count (*) FROM TRANSACTION WHERE account_id = {from_id};")
    before_to_id = run_sql(f"SELECT count (*) FROM TRANSACTION WHERE account_id = {to_id};")
    response = api.post(f"{api_base_url}/transfer", params={
        "fromAccountId": from_id,
        "toAccountId": to_id,
        "amount": amount
    })
    assert response.status_code == 200
    after_from_id = run_sql(f"SELECT count (*) FROM TRANSACTION WHERE account_id = {from_id};")
    after_to_id = run_sql(f"SELECT count (*) FROM TRANSACTION WHERE account_id = {to_id};")
    assert int(after_from_id[0][0]) == int(before_from_id[0][0]) + 1
    assert int(after_to_id[0][0]) == int(before_to_id[0][0]) + 1
    this_query = (
        "SELECT a.id, t.TYPE, t.amount, t.description, t.date "
        "FROM account a "
        "JOIN TRANSACTION t ON a.id = t.ACCOUNT_ID "
        f"WHERE t.amount = {amount} and a.id in ({from_id},{to_id}) ORDER BY t.account_id ;"
    )
    transactions = run_sql(this_query)
    assert len(transactions) == 2
    from_row = None
    to_row = None
    for t in transactions:
        if int(t[0]) == from_id:
            from_row = t
        if int(t[0]) == to_id:
            to_row = t
    assert from_row is not None
    assert to_row is not None
    assert  from_row[3] == "Funds Transfer Sent"
    assert float(from_row[2]) == float(to_row[2]) == amount
    assert to_row[3] == "Funds Transfer Received"

    







    



    


