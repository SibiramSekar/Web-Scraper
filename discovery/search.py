import httpx

import config
from utils.logger import get_logger

log = get_logger("discovery")
API_URL = "https://api.tavily.com/search"


def search_web(phrase):
    try:
        response = httpx.post(
            API_URL,
            headers={"Authorization": f"Bearer {config.TAVILY_API_KEY}"},
            json={"query": phrase, "max_results": config.RESULTS_PER_SEARCH},
            timeout=config.TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except httpx.HTTPError as error:
        log.error("Search failed for '%s': %s", phrase, error)
        return []
    return [result["url"] for result in response.json().get("results", [])]


def find_urls(phrases):
    urls = []
    for phrase in phrases:
        urls.extend(search_web(phrase))
    return urls
