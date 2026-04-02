from playwright.sync_api import sync_playwright

class DeviceManager:
    def start_web(self, headless=True):
        pw = sync_playwright().start()
        browser = pw.chromium.launch(headless=headless)
        page = browser.new_page()
        return pw, browser, page

    def stop_web(self, pw, browser):
        browser.close()
        pw.stop()
