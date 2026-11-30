"""HTTP session that logs in to OrangeHRM the same way the browser does."""
import html  # decode &quot; in the login page
import re  # find the CSRF token

import requests  # HTTP library

from utils import config  # base URL and timeout


class ApiError(Exception):
    """Raised when the API layer cannot do what was asked."""


class ApiClient:
    """One logged-in (or anonymous) HTTP session."""

    def __init__(self, base_url=config.BASE_URL):
        self.root = f"{base_url}/web/index.php"  # prefix of every URL
        self.session = requests.Session()  # remembers cookies between calls

    def request(self, method, path, **kwargs):
        """Send a request and return the raw response, whatever its status."""
        kwargs.setdefault("timeout", config.TIMEOUT)  # never hang forever
        return self.session.request(method, self.root + path, **kwargs)

    def _csrf_token(self):
        """Read the one-time security token embedded in the login page."""
        page = self.request("GET", "/auth/login")
        page.raise_for_status()  # stop early if the site is down
        # The page contains  :token="&quot;THE-TOKEN&quot;"
        match = re.search(r':token="&quot;(.+?)&quot;"', page.text)
        if not match:
            raise ApiError("CSRF token not found on the login page")
        return html.unescape(match.group(1))

    def login(self, username=config.USERNAME, password=config.PASSWORD):
        """Sign in. The session cookie then authorises later API calls."""
        form = {"_token": self._csrf_token(), "username": username, "password": password}
        # Do not follow the redirect: its target tells us whether login worked
        response = self.request("POST", "/auth/validate", data=form, allow_redirects=False)
        target = response.headers.get("Location", "")
        # Success redirects into the app; failure goes back to an /auth/ page
        if response.status_code != 302 or "/auth/" in target:
            raise ApiError(f"Login failed for user {username!r}")
        return self  # allows ApiClient().login()
