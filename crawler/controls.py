import time
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx

import config

robots_cache = {}
last_request = {}


def load_robots(site):
    parser = RobotFileParser()
    try:
        response = httpx.get(f"{site}/robots.txt", headers={"User-Agent": config.USER_AGENT},
                             timeout=config.TIMEOUT_SECONDS, follow_redirects=True)
        status = response.status_code
    except httpx.HTTPError:
        status = None

    if status == 200:
        parser.parse(response.text.splitlines())
    elif status is None or status in (401, 403, 429) or status >= 500:
        parser.parse(["User-agent: *", "Disallow: /"])  # unsure, so stay out
    else:
        parser.parse([])  # no robots.txt: allowed
    return parser


def is_allowed_by_robots(url):
    parts = urlsplit(url)
    site = f"{parts.scheme}://{parts.netloc}"
    if site not in robots_cache:
        robots_cache[site] = load_robots(site)
    return robots_cache[site].can_fetch(config.USER_AGENT, url)


def wait_for_turn(url):
    host = urlsplit(url).netloc
    wait = last_request.get(host, 0) + config.DELAY_SECONDS - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    last_request[host] = time.monotonic()
