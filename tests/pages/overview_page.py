from playwright.sync_api import expect

class OverviewPage:
    def __init__(self, page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Accounts Overview")
        self.accounts_overview = page.get_by_role("link", name= "Accounts Overview")
        self.account_links = page.locator("#accountTable a")
        self.transfer_funds = page.get_by_role("link", name="Transfer Funds")
        self.greeting = page.locator("#leftPanel")
        self.bill_pay = page.get_by_role("link", name="Bill Pay")
        self.update_contact = page.get_by_role("link", name= "Update Contact Info")
        self.request_loan = page.get_by_role("link", name= "Request Loan")
        self.open_new_account = page.get_by_role("link", name= "Open New Account")
        self.find_transactions = page.get_by_role("link", name= "Find Transactions")
        self.total_balance = (
                    page.locator("#accountTable tbody tr")
                        .filter(has_text="Total")
                        .locator("td")
                        .nth(1))

    def balance_of(self, account_id):
        link = self.page.get_by_role("link", name=str(account_id), exact=True)
        row = self.page.locator("#accountTable tbody tr").filter(has=link)
        return row.locator("td").nth(1)        # 0 = Account, 1 = Balance, 2 = Available
        

    def account_ids(self):
        expect(self.account_links.first).to_be_visible()
        return self.account_links.all_inner_texts()

    def go_to_accounts_overview(self):
        self.accounts_overview.click()

    def open_account(self, account_id):
        self.page.get_by_role("link", name=str(account_id), exact=True).click()

    def go_to_transfer_funds(self):
        self.transfer_funds.click()

    def go_to_bill_pay(self):
        self.bill_pay.click()

    def go_to_update_contact(self):
        self.update_contact.click()

    def go_to_request_loan(self):
        self.request_loan.click()

    def go_to_open_new_account(self):
        self.open_new_account.click()

    def go_to_find_transactions(self):
        self.find_transactions.click()

    def log_out(self):
        self.page.get_by_role("link", name="Log Out").click()