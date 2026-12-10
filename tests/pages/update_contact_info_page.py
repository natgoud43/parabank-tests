from playwright.sync_api import expect

class UpdateContactInfoPage:
    def __init__(self,page):
        self.page = page
        self.heading = page.get_by_role("heading", name= "Update Profile")
        self.first_name = page.locator("input[id='customer.firstName']")
        self.last_name = page.locator("input[id='customer.lastName']")
        self.street = page.locator("input[id='customer.address.street']")
        self.city = page.locator("input[id='customer.address.city']")
        self.state = page.locator("input[id='customer.address.state']")
        self.zip = page.locator("input[id='customer.address.zipCode']")
        self.phone = page.locator("input[id='customer.phoneNumber']")
        self.update_button = page.get_by_role("button", name= "Update Profile")
        self.updated_heading = page.get_by_role("heading", name= "Profile Updated")
        self.updated_greeting = page.locator("#leftPanel")

    def update_contact(self, first_name, last_name):
        expect(self.heading).to_be_visible()
        expect(self.first_name).not_to_have_value("")
        self.first_name.fill(first_name)
        self.last_name.fill(last_name)
        self.update_button.click()









    

