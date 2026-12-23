import httpx

import config
from crawler.controls import is_allowed_by_robots, wait_for_turn
from utils.logger import get_logger

log = get_logger("crawler")


def fetch_page(url):
    """Returns (final_url, html), or None if the page can't be used."""
    if not is_allowed_by_robots(url):
        log.info("Blocked by robots.txt: %s", url)
        return None

    for attempt in range(config.RETRIES + 1):
        wait_for_turn(url)
        try:
            response = httpx.get(url, headers={"User-Agent": config.USER_AGENT},
                                 timeout=config.TIMEOUT_SECONDS, follow_redirects=True)
        except httpx.HTTPError as error:
            log.warning("Attempt %d failed for %s: %s", attempt + 1, url, error)
            continue
        if response.status_code == 429 or response.status_code >= 500:
            log.warning("Attempt %d got %d for %s", attempt + 1, response.status_code, url)
            continue
        if not response.is_success or "html" not in response.headers.get("content-type", ""):
            return None
        final_url = str(response.url)
        if not is_allowed_by_robots(final_url):
            return None
        return final_url, response.text
    return None
