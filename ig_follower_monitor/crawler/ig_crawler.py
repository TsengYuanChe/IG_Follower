"""Instagram follower crawler using Selenium."""

from __future__ import annotations

import logging
import time
from typing import List

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import settings

INSTAGRAM_LOGIN_URL = "https://www.instagram.com/accounts/login/"
MAX_FETCH = 100


def create_driver() -> webdriver.Chrome:
    """Create and return a configured Chrome WebDriver instance."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,2000")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    if settings.chrome_driver_path:
        service = Service(executable_path=settings.chrome_driver_path)
        driver = webdriver.Chrome(service=service, options=options)
    else:
        driver = webdriver.Chrome(options=options)

    driver.set_page_load_timeout(60)
    return driver


def _click_first_matching_button(driver: webdriver.Chrome, xpath_candidates: list[str]) -> bool:
    for xpath in xpath_candidates:
        elements = driver.find_elements(By.XPATH, xpath)
        if not elements:
            continue
        try:
            driver.execute_script("arguments[0].click();", elements[0])
            return True
        except Exception:
            continue
    return False


def _dismiss_cookie_banner(driver: webdriver.Chrome) -> None:
    """Best-effort cookie consent dismissal for multiple locales."""
    cookie_btn_xpaths = [
        "//button[contains(., 'Allow all cookies')]",
        "//button[contains(., 'Allow essential and optional cookies')]",
        "//button[contains(., 'Only allow essential cookies')]",
        "//button[contains(., 'Accept All')]",
        "//button[contains(., '接受所有 Cookie')]",
        "//button[contains(., '僅允許必要 Cookie')]",
        "//button[contains(., '只允許必要的 Cookie')]",
    ]
    _click_first_matching_button(driver, cookie_btn_xpaths)


def _wait_for_login_form(driver: webdriver.Chrome, timeout: int = 30):
    wait = WebDriverWait(driver, timeout)
    username_input = wait.until(
        EC.presence_of_element_located(
            (
                By.XPATH,
                "//input[@name='username' or @autocomplete='username' or contains(@aria-label, 'username') or contains(@aria-label, '使用者名稱')]",
            )
        )
    )
    password_input = wait.until(
        EC.presence_of_element_located(
            (
                By.XPATH,
                "//input[@name='password' or @autocomplete='current-password' or @type='password']",
            )
        )
    )
    return username_input, password_input


def login_instagram(driver: webdriver.Chrome) -> None:
    """Log in to Instagram with configured credentials."""
    if not settings.ig_username or not settings.ig_password:
        raise ValueError("IG_USERNAME and IG_PASSWORD must be set")

    wait = WebDriverWait(driver, 30)
    driver.get("https://www.instagram.com/")
    _dismiss_cookie_banner(driver)

    if "accounts/login" not in driver.current_url:
        login_clicked = _click_first_matching_button(
            driver,
            [
                "//a[contains(@href, '/accounts/login')]",
                "//span[contains(., 'Log in')]/ancestor::a[1]",
                "//span[contains(., '登入')]/ancestor::a[1]",
            ],
        )
        if not login_clicked:
            driver.get(INSTAGRAM_LOGIN_URL)
    else:
        driver.get(INSTAGRAM_LOGIN_URL)

    _dismiss_cookie_banner(driver)

    try:
        username_input, password_input = _wait_for_login_form(driver, timeout=30)
    except TimeoutException:
        # Retry once in case Instagram served a transient interstitial.
        driver.get(INSTAGRAM_LOGIN_URL)
        _dismiss_cookie_banner(driver)
        try:
            username_input, password_input = _wait_for_login_form(driver, timeout=30)
        except TimeoutException:
            logging.error("Unable to locate Instagram login form")
            logging.error("Current URL: %s", driver.current_url)
            logging.error("Page title: %s", driver.title)
            with open("debug_login_failure.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            raise

    username_input.clear()
    username_input.send_keys(settings.ig_username)
    password_input.clear()
    password_input.send_keys(settings.ig_password)

    submit_button = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))
    )
    submit_button.click()

    wait.until(
        lambda d: "accounts/login" not in d.current_url
        and len(d.find_elements(By.CSS_SELECTOR, "nav")) > 0
    )
    logging.info("Instagram login success")


def open_followers_popup(driver: webdriver.Chrome) -> None:
    """Navigate to target account and open the followers popup."""
    if not settings.target_account:
        raise ValueError("TARGET_ACCOUNT must be set")

    wait = WebDriverWait(driver, 30)
    profile_url = f"https://www.instagram.com/{settings.target_account}/"
    driver.get(profile_url)

    followers_link = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//a[contains(@href, '/followers') and not(contains(@href, '/following'))]",
            )
        )
    )
    followers_link.click()

    wait.until(EC.presence_of_element_located((By.XPATH, "//div[@role='dialog']")))
    logging.info("Followers popup opened for account: %s", settings.target_account)


def _find_scroll_container(driver: webdriver.Chrome):
    dialog = driver.find_element(By.XPATH, "//div[@role='dialog']")
    return driver.execute_script(
        """
        const dialog = arguments[0];
        const nodes = dialog.querySelectorAll('div');
        for (const node of nodes) {
            if (node.scrollHeight > node.clientHeight && node.clientHeight > 0) {
                return node;
            }
        }
        return null;
        """,
        dialog,
    )


def _extract_usernames(driver: webdriver.Chrome) -> List[str]:
    anchors = driver.find_elements(
        By.XPATH,
        "//div[@role='dialog']//a[starts-with(@href, '/') and not(contains(@href, '/p/'))]",
    )

    usernames: List[str] = []
    seen: set[str] = set()
    for anchor in anchors:
        href = anchor.get_attribute("href") or ""
        parts = href.rstrip("/").split("/")
        if len(parts) < 4:
            continue
        username = parts[-1].strip()
        if not username or username in seen:
            continue
        seen.add(username)
        usernames.append(username)
    return usernames


def scroll_and_collect_followers(driver: webdriver.Chrome, max_fetch: int = MAX_FETCH) -> List[str]:
    """Scroll popup and collect follower usernames in displayed order."""
    followers: List[str] = []
    stable_rounds = 0

    for _ in range(40):
        extracted = _extract_usernames(driver)
        followers = extracted[:max_fetch]

        if len(followers) >= max_fetch:
            break

        try:
            container = _find_scroll_container(driver)
            if container is None:
                break

            last_size = len(extracted)
            driver.execute_script(
                "arguments[0].scrollTop = arguments[0].scrollHeight", container
            )
            time.sleep(1.2)
            new_size = len(_extract_usernames(driver))

            if new_size <= last_size:
                stable_rounds += 1
            else:
                stable_rounds = 0

            if stable_rounds >= 3:
                break
        except (NoSuchElementException, TimeoutException):
            logging.exception("Failed while scrolling follower popup")
            break

    return followers


def get_latest_followers() -> List[str]:
    """Return up to 100 latest followers ordered newest to oldest."""
    driver = create_driver()
    try:
        login_instagram(driver)
        open_followers_popup(driver)
        followers = scroll_and_collect_followers(driver, MAX_FETCH)
        logging.info("Followers fetched: %d", len(followers))
        return followers
    except Exception:
        logging.exception("Crawler execution failed")
        return []
    finally:
        driver.quit()
