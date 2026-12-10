from playwright.sync_api import expect

class OverviewPage:
    def __init__(self, page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Accounts Overview")
        self.account_links = page.locator("#accountTable a")
        self.greeting = page.locator("#leftPanel")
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

    def open_account(self, account_id):
        self.page.get_by_role("link", name=str(account_id), exact=True).click()

    