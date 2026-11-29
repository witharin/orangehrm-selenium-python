"""Creates configured WebDriver instances."""
from selenium import webdriver  # browser drivers
from selenium.webdriver.chrome.service import Service as ChromeService  # custom driver path

from utils import config  # project settings


def create_driver(headless=config.HEADLESS):
    """Return a new Chrome session. The caller must call quit()."""
    options = webdriver.ChromeOptions()  # Chrome start-up settings
    if headless:
        options.add_argument("--headless=new")  # no visible window
    options.add_argument("--window-size=1920,1080")  # desktop layout, side menu visible
    options.add_argument("--no-sandbox")  # needed in most CI containers
    options.add_argument("--disable-dev-shm-usage")  # avoid crashes on small /dev/shm
    options.add_argument("--lang=en-US")  # tests assert English text
    # Stop Chrome's password popups from covering the page
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    if config.CHROME_BINARY:
        options.binary_location = config.CHROME_BINARY  # non-default Chrome
    # With no path given, Selenium Manager downloads the matching driver
    service = ChromeService(config.CHROMEDRIVER_PATH or None)
    return webdriver.Chrome(options=options, service=service)
