from playwright.sync_api import expect

class OpenNewAccountPage:
    def __init__(self, page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Open New Account")
        self.type = page.locator("#type")
        self.from_account = page.locator("#fromAccountId")
        self.open_button = page.get_by_role("button", name= "Open New Account")
        self.success_heading = page.get_by_role("heading", name="Account Opened!")
        self.new_account = page.locator("#newAccountId")

    def open_new_account(self,from_id):
        expect(self.heading).to_be_visible()
        self.type.select_option(label="CHECKING")
        self.from_account.select_option(str(from_id))
        self.open_button.click()

