from collections import Counter, deque
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import config

SKIP_FILES = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".svg", ".zip", ".mp4", ".doc", ".docx")


def normalize_url(url):
    parts = urlsplit(url.strip())
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query) if not k.startswith("utm_")])
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, query, ""))


def get_domain(url):
    return urlsplit(url).netloc.lower().removeprefix("www.")


def is_allowed_url(url):
    parts = urlsplit(url)
    domain = get_domain(url)
    if parts.scheme not in ("http", "https") or not domain:
        return False
    if parts.path.lower().endswith(SKIP_FILES):
        return False
    return not any(domain == d or domain.endswith("." + d) for d in config.BLOCKED_DOMAINS)


class UrlQueue:
    def __init__(self):
        self.queue = deque()
        self.seen = set()
        self.site_count = Counter()

    def add(self, url, depth=0):
        url = normalize_url(url)
        domain = get_domain(url)
        if url in self.seen or depth > config.MAX_DEPTH or not is_allowed_url(url):
            return
        if self.site_count[domain] >= config.MAX_PAGES_PER_SITE:
            return
        self.seen.add(url)
        self.site_count[domain] += 1
        self.queue.append((url, depth))

    def next(self):
        return self.queue.popleft()  # first in, first out = breadth-first

    def __len__(self):
        return len(self.queue)
