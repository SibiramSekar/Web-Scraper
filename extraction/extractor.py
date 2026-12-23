from datetime import datetime, timezone

import trafilatura
from bs4 import BeautifulSoup

from frontier.url_queue import get_domain
from models import PageRecord


def get_title(soup):
    return soup.title.get_text(strip=True) if soup.title else ""


def get_description(soup):
    tag = soup.find("meta", attrs={"name": "description"})
    return tag.get("content", "").strip() if tag else ""


def extract_page(url, html):
    text = trafilatura.extract(html)
    if not text:
        return None
    soup = BeautifulSoup(html, "html.parser")
    return PageRecord(
        url=url,
        domain=get_domain(url),
        title=get_title(soup),
        description=get_description(soup),
        text=text,
        fetched_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
