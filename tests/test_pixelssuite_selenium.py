import os
import time
import unittest
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ChromeOptions, EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://www.pixelssuite.com/"
ROOT_DIR = Path(__file__).resolve().parents[1]
ASSET_PATH = ROOT_DIR / "tests" / "assets" / "quadrants.svg"
SCREENSHOT_DIR = ROOT_DIR / "artifacts" / "screenshots"
SELENIUM_CACHE_DIR = ROOT_DIR / "selenium-cache"
HEADLESS = os.getenv("HEADLESS", "1") != "0"
DEMO_WAIT = float(os.getenv("DEMO_WAIT", "0"))
DEMO_HOLD = float(os.getenv("DEMO_HOLD", "0"))


class PixelSuiteSeleniumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        SELENIUM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("SE_CACHE_PATH", str(SELENIUM_CACHE_DIR))

    def setUp(self):
        self.driver = self._build_driver()
        self.wait = WebDriverWait(self.driver, 20)
        self.driver.get(BASE_URL)
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        self._dismiss_optional_popups()

    def tearDown(self):
        try:
            self._hold_for_demo()
        finally:
            self.driver.quit()

    def _build_driver(self):
        download_dir = str((ROOT_DIR / "artifacts" / "downloads").resolve())
        Path(download_dir).mkdir(parents=True, exist_ok=True)

        browser_errors = []

        edge_options = EdgeOptions()
        edge_options.use_chromium = True
        edge_binary = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
        if edge_binary.exists():
            edge_options.binary_location = str(edge_binary)
        edge_options.add_argument("--window-size=1440,1100")
        edge_options.add_experimental_option(
            "prefs",
            {
                "download.default_directory": download_dir,
                "download.prompt_for_download": False,
                "safebrowsing.enabled": True,
            },
        )
        if HEADLESS:
            edge_options.add_argument("--headless=new")
        try:
            return webdriver.Edge(options=edge_options)
        except Exception as exc:
            browser_errors.append(f"Edge failed: {exc}")

        chrome_options = ChromeOptions()
        chrome_binary = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        if chrome_binary.exists():
            chrome_options.binary_location = str(chrome_binary)
        chrome_options.add_argument("--window-size=1440,1100")
        chrome_options.add_experimental_option(
            "prefs",
            {
                "download.default_directory": download_dir,
                "download.prompt_for_download": False,
                "safebrowsing.enabled": True,
            },
        )
        if HEADLESS:
            chrome_options.add_argument("--headless=new")
        try:
            return webdriver.Chrome(options=chrome_options)
        except Exception as exc:
            browser_errors.append(f"Chrome failed: {exc}")

        raise RuntimeError("Could not start Edge or Chrome.\n" + "\n".join(browser_errors))

    def _dismiss_optional_popups(self):
        candidates = [
            (By.XPATH, "//button[normalize-space()='Accept']"),
            (By.XPATH, "//button[contains(., 'Accept All')]"),
            (By.XPATH, "//button[contains(., 'I agree')]"),
            (By.XPATH, "//button[contains(., 'Got it')]"),
            (By.CSS_SELECTOR, ".fc-button-primary"),
        ]
        for by, value in candidates:
            try:
                btn = WebDriverWait(self.driver, 2).until(EC.element_to_be_clickable((by, value)))
                self.driver.execute_script("arguments[0].click();", btn)
                self._pause(0.5)
                break
            except Exception:
                continue

    def _click_button(self, text):
        locator = (
            By.XPATH,
            f"//button[normalize-space()='{text}' or contains(normalize-space(), '{text}')]",
        )
        button = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script("arguments[0].click();", button)
        self._pause()

    def _open_feature(self, menu_text, item_text, heading_text):
        self._click_button(menu_text)
        self._click_button(item_text)
        self.wait.until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f"//*[self::div or self::h1 or self::h2][normalize-space()='{heading_text}']",
                )
            )
        )
        self._pause()

    def _upload_fixture(self):
        file_input = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
        file_input.send_keys(str(ASSET_PATH))
        self.wait.until(lambda d: self._canvas_size()["width"] > 0 and self._canvas_size()["height"] > 0)
        self._pause()

    def _canvas_size(self):
        canvas = self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "canvas")))
        return self.driver.execute_script(
            "return {width: arguments[0].width, height: arguments[0].height};",
            canvas,
        )

    def _canvas_pixel(self, x, y):
        canvas = self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "canvas")))
        return self.driver.execute_script(
            """
            const canvas = arguments[0];
            const ctx = canvas.getContext('2d');
            const data = ctx.getImageData(arguments[1], arguments[2], 1, 1).data;
            return Array.from(data);
            """,
            canvas,
            x,
            y,
        )

    def _set_range_value(self, value):
        slider = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='range']")))
        self.driver.execute_script(
            """
            const slider = arguments[0];
            const value = arguments[1];
            slider.value = value;
            slider.dispatchEvent(new Event('input', { bubbles: true }));
            slider.dispatchEvent(new Event('change', { bubbles: true }));
            """,
            slider,
            str(value),
        )

    def _number_inputs(self):
        return self.wait.until(
            lambda d: d.find_elements(By.CSS_SELECTOR, "input[type='number']")
            if len(d.find_elements(By.CSS_SELECTOR, "input[type='number']")) >= 2
            else False
        )

    def _checkbox_by_label(self, label_text):
        return self.wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    f"//label[contains(normalize-space(), '{label_text}')]//input[@type='checkbox']",
                )
            )
        )

    def _save_screenshot(self, name):
        path = SCREENSHOT_DIR / f"{name}.png"
        self.driver.save_screenshot(str(path))

    def _pause(self, seconds=None):
        delay = DEMO_WAIT if seconds is None else seconds
        if delay > 0:
            time.sleep(delay)

    def _hold_for_demo(self):
        if DEMO_HOLD > 0:
            time.sleep(DEMO_HOLD)

    def test_resize_image_updates_canvas_and_aspect_ratio(self):
        self._open_feature("Resize", "Resize Image", "Resize Image")
        self._upload_fixture()

        original_text = self.wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[contains(normalize-space(), 'Original: 120x60')]")
            )
        )
        self.assertIn("120x60", original_text.text)

        width_input, height_input = self._number_inputs()[:2]
        width_input.clear()
        width_input.send_keys("240")
        self._pause()

        self.wait.until(lambda d: height_input.get_attribute("value") == "120")
        self.wait.until(lambda d: self._canvas_size() == {"width": 240, "height": 120})
        self._pause()

        keep_aspect = self._checkbox_by_label("Keep aspect")
        if keep_aspect.is_selected():
            keep_aspect.click()
            self._pause()

        height_input.clear()
        height_input.send_keys("80")
        self._pause()

        self.wait.until(lambda d: self._canvas_size() == {"width": 240, "height": 80})
        self._pause()
        self._save_screenshot("resize-image")

    def test_rotate_image_90_degrees_swaps_canvas_dimensions(self):
        self._open_feature("More", "Rotate Image", "Rotate Image")
        self._upload_fixture()

        self.wait.until(lambda d: self._canvas_size() == {"width": 120, "height": 60})
        self._pause()
        self._click_button("+90°")
        self.wait.until(lambda d: self._canvas_size() == {"width": 60, "height": 120})
        self._pause()

        self._click_button("Reset")
        self.wait.until(lambda d: self._canvas_size() == {"width": 120, "height": 60})
        self._pause()
        self._save_screenshot("rotate-image")

    def test_flip_image_changes_preview_orientation(self):
        self._open_feature("More", "Flip Image", "Flip Image")
        self._upload_fixture()

        baseline = self._canvas_pixel(10, 10)
        self.assertGreater(baseline[0], 200)
        self.assertLess(baseline[1], 80)
        self.assertLess(baseline[2], 80)

        flip_horizontal = self._checkbox_by_label("Flip Horizontal")
        flip_horizontal.click()
        self._pause()
        self.wait.until(lambda d: self._canvas_pixel(10, 10)[1] > 200)

        horizontal_pixel = self._canvas_pixel(10, 10)
        self.assertLess(horizontal_pixel[0], 80)
        self.assertGreater(horizontal_pixel[1], 200)
        self.assertLess(horizontal_pixel[2], 80)

        flip_horizontal.click()
        self._pause()
        flip_vertical = self._checkbox_by_label("Flip Vertical")
        flip_vertical.click()
        self._pause()
        self.wait.until(lambda d: self._canvas_pixel(10, 10)[2] > 200)

        vertical_pixel = self._canvas_pixel(10, 10)
        self.assertLess(vertical_pixel[0], 80)
        self.assertLess(vertical_pixel[1], 80)
        self.assertGreater(vertical_pixel[2], 200)
        self._save_screenshot("flip-image")


if __name__ == "__main__":
    unittest.main(verbosity=2)
