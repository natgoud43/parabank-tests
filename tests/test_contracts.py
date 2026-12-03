import pytest
from jsonschema import validate
from schemas import CUSTOMER_SCHEMA, CUSTOMER_ACCOUNT_SCHEMA, ACCOUNT_SCHEMA, TRANSACTIONS_SCHEMA

@pytest.mark.parametrize(
    "path, schema_name",
    [
        ("/customers/{customer_id}", CUSTOMER_SCHEMA),
        ("/customers/{customer_id}/accounts", CUSTOMER_ACCOUNT_SCHEMA),
        ("/accounts/{account_id}", ACCOUNT_SCHEMA),
        ("/accounts/{account_id}/transactions", TRANSACTIONS_SCHEMA),
    ],
    ids=["CUSTOMER", "CUSTOMER_ACCOUNT", "ACCOUNT", "TRANSACTIONS"],
)
def test_contract(api, api_base_url, schema_name, path, first_account_fresh, fresh_user, second_account_id, amount):
    from_account_id = first_account_fresh["id"]
    to_account_id = second_account_id
    transfer_response = api.post(f"{api_base_url}/transfer", params={
        "fromAccountId": from_account_id,
        "toAccountId": to_account_id,
        "amount": amount
        })
    assert transfer_response.status_code == 200
    path = path.format(customer_id=fresh_user["customer_id"], account_id=from_account_id)
    response = api.get(f"{api_base_url}{path}")
    assert response.json(), f"Empty body for {path}"
    assert response.status_code == 200
    validate(instance=response.json(), schema=schema_name)




