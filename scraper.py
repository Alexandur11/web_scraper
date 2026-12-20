import random
import time
from pathlib import Path

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
from selenium import webdriver

class Scraper:
    def __init__(self,
                 window_size: tuple[int, int] = (1920, 1080),
                 headless: bool = True,
                 timeout: int = 10,
                 url: str = None,
                 download_dir: str = None,
                 ):
        self.options = Options()

        # --- Automation flags and preferences ---
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.options.add_experimental_option("useAutomationExtension", False)
        prefs = {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.default_content_setting_values.notifications": 2,
            "download.prompt_for_download": False,  # never show the Save As window
            "plugins.always_open_pdf_externally": True,  # download PDFs instead of opening them
            "intl.accept_languages": "bg-BG,bg,en-US,en",  # language the site is asked for
        }
        if download_dir is not None:
            # Must be an absolute path, or Chrome ignores it
            prefs["download.default_directory"] = str(Path(download_dir).resolve())
        self.options.add_experimental_option("prefs", prefs)

        # --- Stability ---
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--disable-gpu")
        self.options.add_argument("--disable-extensions")
        self.options.add_argument("--disable-infobars")
        self.options.add_argument("--disable-popup-blocking")
        self.options.add_argument("--start-maximized")
        self.options.add_argument("--lang=bg-BG")  # match locale to the site being scraped

        # --- Skip Chrome's first-run screens ---
        self.options.add_argument("--no-first-run")
        self.options.add_argument("--no-default-browser-check")

        width, height = window_size
        self.options.add_argument(f"--window-size={width},{height}")

        if headless:
            self.options.add_argument("--headless=new")

        self.driver = webdriver.Chrome(options=self.options)
        self.wait = WebDriverWait(self.driver, timeout)

        if download_dir is not None:
            # Replace a file that has the same name. Without this, Chrome keeps
            # the old one and saves the new one as "data (1).zip".
            self.driver.execute_cdp_cmd("Browser.setDownloadBehavior", {
                "behavior": "allow",
                "downloadPath": prefs["download.default_directory"],
            })

        if url is not None:
            try:
                self.driver.get(url)
            except Exception:
                self.close()  # don't leave Chrome running if the page can't be opened
                raise

    # --- Lifecycle ---

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def close(self):
        """Close the browser. Any download still running is cancelled."""
        self.driver.quit()

    # --- Page interaction ---

    def random_sleep(self, x: float, y: float):
        """Sleep for a random duration between x and y seconds (human-like jitter)."""
        duration = random.uniform(x, y)
        time.sleep(duration)

    def get_link(self, xpath: str) -> str:
        try:
            element = self.wait.until(
                EC.visibility_of_element_located((By.XPATH, xpath))
            )
        except TimeoutException as e:
            raise TimeoutException(f"Link not visible: {xpath}") from e

        return element.get_attribute("href")

    def click_element(self, button_xpath: str = None):
        if not button_xpath:
            raise ValueError("button_xpath is required")

        try:
            element = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, button_xpath))
            )
        except TimeoutException as e:
            raise TimeoutException(f"Element not clickable: {button_xpath}") from e

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element
        )

        try:
            element.click()
        except ElementClickInterceptedException:
            # Something (e.g. an ad) is covering the element, so click it via JavaScript
            self.driver.execute_script("arguments[0].click();", element)

    def input_data(self, data: str, field_xpath: str):
        if data is None:
            raise ValueError("data is required")
        if not field_xpath:
            raise ValueError("field_xpath is required")
        try:
            field = self.wait.until(
                EC.presence_of_element_located((By.XPATH, field_xpath))
            )
            # File upload fields are often hidden and can't be cleared
            if field.get_attribute("type") != "file":
                field = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, field_xpath))
                )
                if field.tag_name != "select":
                    field.clear()
        except TimeoutException as e:
            raise TimeoutException(f"Field not found or not ready: {field_xpath}") from e
        field.send_keys(data)

    def get_text_from_element(self, element_xpath: str) -> str:
        """Wait until the element has visible text, then return it."""
        try:
            return self.wait.until(
                lambda driver: driver.find_element(By.XPATH, element_xpath).text.strip()
            )
        except TimeoutException as e:
            raise TimeoutException(f"Element missing or has no visible text: {element_xpath}") from e
