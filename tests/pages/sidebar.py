class Sidebar:
    def __init__(self, page):
        self.page = page
        self.accounts_overview = page.get_by_role("link", name= "Accounts Overview")
        self.transfer_funds = page.get_by_role("link", name="Transfer Funds")
        self.bill_pay = page.get_by_role("link", name="Bill Pay")
        self.update_contact = page.get_by_role("link", name= "Update Contact Info")
        self.request_loan = page.get_by_role("link", name= "Request Loan")
        self.open_new_account = page.get_by_role("link", name= "Open New Account")
        self.find_transactions = page.get_by_role("link", name= "Find Transactions")

    def go_to_accounts_overview(self):
        self.accounts_overview.click()

    def go_to_transfer_funds(self):
        self.transfer_funds.click()

    def go_to_bill_pay(self):
        self.bill_pay.click()

    def go_to_update_contact(self):
        self.update_contact.click()

    def go_to_request_loan(self):
        self.request_loan.click()

    def go_to_find_transactions(self):
        self.find_transactions.click()
    
    def go_to_open_new_account(self):
        self.open_new_account.click()

    def log_out(self):
        self.page.get_by_role("link", name="Log Out").click()