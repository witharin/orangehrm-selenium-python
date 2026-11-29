"""Central settings. Each value can be overridden with an environment variable."""
import os  # read environment variables

# Application root, without a trailing slash
BASE_URL = os.getenv("BASE_URL", "https://opensource-demo.orangehrmlive.com").rstrip("/")

# Public demo credentials (never hard-code real secrets like this)
USERNAME = os.getenv("OHRM_USERNAME", "Admin")
PASSWORD = os.getenv("OHRM_PASSWORD", "admin123")

# Run without a visible window unless HEADLESS=false (or pytest --headed)
HEADLESS = os.getenv("HEADLESS", "true").lower() != "false"

# Maximum seconds to wait for an element; the public demo can be slow
TIMEOUT = int(os.getenv("TIMEOUT", "60"))

# Optional paths for locked-down machines; empty means Selenium finds them itself
CHROME_BINARY = os.getenv("CHROME_BINARY", "")
CHROMEDRIVER_PATH = os.getenv("CHROMEDRIVER_PATH", "")
