from playwright.sync_api import sync_playwright

URL = "https://ravi-ai-interviewer.streamlit.app/"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL, timeout=90000)
    page.wait_for_timeout(10000)
    button = page.get_by_role("button", name="Yes, get this app back up!")
    if button.count() > 0:
        button.click()
        print("Jagaya:", URL)
    else:
        print("Wake button nahi mila:", URL)
    page.wait_for_timeout(60000)
    browser.close()
