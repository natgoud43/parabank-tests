from playwright.sync_api import expect

class RequestLoanPage:
    def __init__(self,page):
        self.page = page
        self.heading = page.get_by_role("heading", name= "Apply for a Loan")
        self.loan_amount = page.locator("#amount")
        self.down_payment = page.locator("#downPayment")
        self.from_account = page.locator("#fromAccountId")
        self.apply_button = page.get_by_role("button", name= "Apply Now")
        self.success_heading = page.get_by_role("heading", name= "Loan Request Processed")
        self.new_account = page.locator("#loanRequestApproved #newAccountId")
        self.status = page.locator("#requestLoanResult #loanStatus")

    def request_loan(self, loan_amount, down_payment, from_account):
        expect(self.heading).to_be_visible()
        self.loan_amount.fill(str(loan_amount))
        self.down_payment.fill(str(down_payment))
        self.from_account.select_option(str(from_account))
        self.apply_button.click()









    

