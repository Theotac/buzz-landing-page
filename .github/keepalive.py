"""Open the Streamlit app in a headless browser so it doesn't go to sleep, and wake it if it already has."""
import os

from playwright.sync_api import sync_playwright

URL = os.environ.get("APP_URL", "https://learneaiwithbuzz.streamlit.app/")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=90_000)
    page.wait_for_timeout(8_000)
    wake = page.get_by_role("button", name="Yes, get this app back up")
    if wake.count():
        print("App was asleep; waking it up.")
        wake.first.click()
        page.wait_for_timeout(60_000)            # give it time to boot
    else:
        print("App is awake.")
    page.wait_for_timeout(15_000)                # stay a moment so the visit counts
    browser.close()
