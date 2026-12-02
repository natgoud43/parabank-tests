import pytest, uuid
from playwright.sync_api import expect
from pages.update_contact_info_page import UpdateContactInfoPage
from jsonschema import validate
from schemas import CUSTOMER_SCHEMA, ACCOUNT_SCHEMA

def test_customer_has_a_name(api, api_base_url, test_user):
    response = api.get(f"{api_base_url}/customers/{test_user['customer_id']}")
    assert response.status_code == 200
    body = response.json()
    validate(instance= body, schema= CUSTOMER_SCHEMA)
    assert body["firstName"]
    assert body["lastName"]

def test_customer_address_has_all_fields(api, api_base_url, test_user):
    customer_id = test_user["customer_id"]
    response = api.get(f"{api_base_url}/customers/{customer_id}")
    assert response.status_code == 200
    body = response.json()
    for key in ["street","city","state","zipCode"]:
        assert key in body["address"]

@pytest.mark.parametrize("id, response_code", [
    pytest.param("0", 404, marks=pytest.mark.xfail(raises=AssertionError, reason="Parabank returns 400")),
    pytest.param("99999999", 404, marks=pytest.mark.xfail(raises=AssertionError, reason="Parabank returns 400")),
    ("-1", 400),
    ("abc", 404)
])
def test_not_existing_and_invalid_customer_id(api, api_base_url, id, response_code):
    response = api.get(f"{api_base_url}/customers/{id}")
    assert response.status_code == response_code

def test_greeting_message_uses_correct_customer_name(api, api_base_url, overview, test_user):
    customer_id = test_user["customer_id"]
    response = api.get(f"{api_base_url}/customers/{customer_id}")
    assert response.status_code == 200
    body = response.json()
    assert body
    customer_first_name = body["firstName"]
    customer_last_name = body["lastName"]
    expect(overview.greeting).to_contain_text("Welcome")
    expect(overview.greeting).to_contain_text(f" {customer_first_name} {customer_last_name}")

def test_updated_profile_is_saved(page, overview, test_user, api, api_base_url):
    update_name = f"name_{uuid.uuid4().hex[:4]}"
    update_last_name = f"surname_{uuid.uuid4().hex[:5]}"
    customer_id = test_user["customer_id"]
    overview.go_to_update_contact()
    update_page = UpdateContactInfoPage(page)
    expect(update_page.heading).to_be_visible()
    update_page.update_contact(update_name, update_last_name)
    expect(update_page.updated_heading).to_be_visible()
    response = api.get(f"{api_base_url}/customers/{customer_id}")
    assert response.status_code == 200
    customer_details = response.json()
    assert customer_details["firstName"] == update_name
    assert customer_details["lastName"] == update_last_name

@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Greeting keeps the login-time name until the user logs in again (found Nov 29)",
)
def test_updated_contact_name_returns_in_greeting(page, overview):
    update_name = f"name_{uuid.uuid4().hex[:4]}"
    update_last_name = f"surname_{uuid.uuid4().hex[:5]}"
    overview.go_to_update_contact()
    update_page = UpdateContactInfoPage(page)
    expect(update_page.heading).to_be_visible()
    update_page.update_contact(update_name, update_last_name)
    expect(update_page.updated_heading).to_be_visible()
    expect(update_page.updated_greeting).to_contain_text(f"{update_name} {update_last_name}")
    


    
