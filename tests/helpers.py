from playwright.sync_api import expect
import requests, uuid, subprocess

def run_sql(query):
    result = subprocess.run(["java", "-cp", "drivers/hsqldb-2.7.4.jar", "tools/RunSql.java", query], capture_output= True, text= True)
    if result.returncode != 0:
        raise RuntimeError(f"SQL failed: {result.stderr}")
    lines = result.stdout.splitlines()
    rows = []
    for line in lines:
        rows.append(line.split("\t"))
    return rows

def get_balance(api, api_base_url, account_id):
    response = api.get(f"{api_base_url}/accounts/{account_id}")
    response.raise_for_status()
    return response.json()["balance"]

def find_transactions(api, api_base_url, account_id, description):
    response = api.get(f"{api_base_url}/accounts/{account_id}/transactions")
    response.raise_for_status()
    transactions = response.json()
    mine = [t for t in transactions if t["description"] == description]
    return mine
#descriptions: "Funds Transfer Recieved", "Funds Transfer Sent", "Bill Payment to {name}"

def register_user(base_url, api, api_base_url):
    username = f"qa_{uuid.uuid4().hex[:8]}"
    password = "Tester12345"
    session = requests.Session()
    session.get(f"{base_url}register.htm")                 # 1. open the page → receive the cookie 

    form = {
        "customer.firstName": username,
        "customer.lastName": "Proud",
        "customer.address.street": "Street str. 12",
        "customer.address.city": "City",
        "customer.address.state": "State",
        "customer.address.zipCode": "123456",
        "customer.phoneNumber": "8575645455",
        "customer.ssn": "344556565",
        "customer.username": username,
        "customer.password": "Tester12345",
        "repeatedPassword": "Tester12345"
}
    registration = session.post(f"{base_url}register.htm", data=form)
    registration.raise_for_status()
    if  f"Welcome {username}" not in registration.text:
        raise RuntimeError(f"Registration failed for {username}: no 'Welcome' on the page (status {registration.status_code})")
    session.close()
    
    response = api.get(f"{api_base_url}/login/{username}/{password}")
    response.raise_for_status()
    customer_id = response.json()["id"]
    return{"username": username, "password": password, "customer_id": customer_id}

def parse_balance(text):
    balance = float(text.replace("$", "").replace(",", ""))
    return balance 

