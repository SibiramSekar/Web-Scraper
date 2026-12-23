from urllib.parse import urljoin

from bs4 import BeautifulSoup

from frontier.url_queue import get_domain

USEFUL_WORDS = ("about", "product", "service", "solution", "company", "automation",
                "unternehmen", "produkte", "leistungen", "loesungen", "lösungen")


def find_links(page_url, html):
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for tag in soup.find_all("a", href=True):
        url = urljoin(page_url, tag["href"])
        label = f"{tag['href']} {tag.get_text()}".lower()
        if get_domain(url) == get_domain(page_url) and any(word in label for word in USEFUL_WORDS):
            links.append(url)
    return links
