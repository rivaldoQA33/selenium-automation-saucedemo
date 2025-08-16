import os
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as GeckoService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager

BASE_URL = "https://www.saucedemo.com/"

def build_driver(browser="chrome", headless=True):
    try:
        if browser == "firefox":
            opts = FirefoxOptions()
            if headless:
                opts.add_argument("-headless")
            return webdriver.Firefox(
                service=GeckoService(GeckoDriverManager().install()),
                options=opts
            )
        else:
            opts = ChromeOptions()
            if headless:
                opts.add_argument("--headless=new")
            return webdriver.Chrome(
                service=ChromeService(ChromeDriverManager().install()),
                options=opts
            )
    except WebDriverException as e:
        raise RuntimeError(f"Gagal membuat driver untuk {browser}: {e}")

def login_safe(d, user, pwd):
    """Exception handling: kalau element tidak ketemu → simpan screenshot & lempar error."""
    try:
        d.find_element(By.ID, "user-name").send_keys(user)
        d.find_element(By.ID, "password").send_keys(pwd)
        d.find_element(By.ID, "login-button").click()
    except NoSuchElementException as e:
        d.save_screenshot("screenshot_exception.png")  # bukti exception handling
        raise AssertionError(f"Element tidak ditemukan. Screenshot disimpan.") from e

class TestLogin(unittest.TestCase):
    def setUp(self):
        # Baca env kalau ada, default: chrome headless
        browser = os.getenv("BROWSER", "chrome").lower()
        headless = os.getenv("HEADLESS", "1") == "1"
        self.driver = build_driver(browser, headless)
        self.driver.implicitly_wait(5)
        self.driver.get(BASE_URL)

    def tearDown(self):
        self.driver.quit()

    # Positive case (wajib) + assertion
    def test_login_positive(self):
        d = self.driver
        login_safe(d, "standard_user", "secret_sauce")
        self.assertIn("inventory.html", d.current_url)

    # Negative case (yang memang bisa negatif)
    def test_login_negative_wrong_password(self):
        d = self.driver
        login_safe(d, "standard_user", "salah")
        error = d.find_element(By.CSS_SELECTOR, "h3[data-test='error']").text
        self.assertIn("do not match", error)

    # Headless + Cross-browser minimal (fitur: login positif)
    def test_login_positive_cross_browser(self):
        # Jalankan login positif di Chrome & Firefox (headless)
        for browser in ["chrome", "firefox"]:
            with self.subTest(browser=browser):
                d = build_driver(browser=browser, headless=True)
                try:
                    d.implicitly_wait(5)
                    d.get(BASE_URL)
                    login_safe(d, "standard_user", "secret_sauce")
                    self.assertIn("inventory.html", d.current_url)
                finally:
                    d.quit()

if __name__ == "__main__":
    unittest.main(verbosity=2)