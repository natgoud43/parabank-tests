from playwright.sync_api import expect

class FindTransactionsPage:
    def __init__(self, page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Find Transactions")
        self.account_id = page.locator("#accountId")
        self.amount = page.locator("#amount")
        self.find_button = page.locator("#findByAmount")
        self.success_heading = page.get_by_role("heading", name="Transaction Result")
        self.results_table = page.locator("#transactionTable")
        self.transfer_sent = self.results_table.get_by_role("link", name= "Funds Transfer Sent", exact=True)
        self.transfer_received = self.results_table.get_by_role("link", name= "Funds Transfer Received", exact=True)
        self.bill_pay = self.results_table.get_by_role("link", name= "Bill Payment")
        
    def find_by_amount(self, account_id, amount):
        expect(self.heading).to_be_visible()
        self.account_id.select_option(str(account_id))
        self.amount.fill(str(amount))
        self.find_button.click()

