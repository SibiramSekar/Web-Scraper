import sys

import config
from crawler.fetcher import fetch_page
from crawler.link_extractor import find_links
from discovery.search import find_urls
from extraction.extractor import extract_page
from frontier.url_queue import UrlQueue, is_allowed_url
from matching.scorer import best_per_site, score_pages
from query_processing.parser import parse_query
from query_processing.query_builder import build_query
from storage.database import remove_duplicates, save_records
from storage.export import export_csv, export_json
from utils.logger import get_logger

log = get_logger("main")


def crawl(urls):
    queue = UrlQueue()
    for url in urls:
        queue.add(url)

    records, visited = [], 0
    while queue and visited < config.MAX_PAGES:
        url, depth = queue.next()
        visited += 1
        log.info("[%d] %s", visited, url)
        try:
            page = fetch_page(url)
            if page is None:
                continue
            final_url, html = page
            if not is_allowed_url(final_url):
                continue
            record = extract_page(final_url, html)
            if record:
                records.append(record)
            for link in find_links(final_url, html):
                queue.add(link, depth + 1)
        except Exception:  # one bad page must not stop the run
            log.exception("Failed on %s", url)
    return records


def show_results(records):
    if not records:
        print("No relevant results found.")
    for number, record in enumerate(records, 1):
        print(f"\n{number}. {record.title or record.domain}  (score {record.score})")
        print(f"   {record.url}")
        print(f"   {record.description[:200]}")


def main():
    if not config.TAVILY_API_KEY:
        sys.exit("Add TAVILY_API_KEY to the .env file first.")
    text = " ".join(sys.argv[1:]) or input("Search request: ")

    query = build_query(parse_query(text))
    if not query.keywords:
        sys.exit("No keywords found. Try a more specific request.")
    log.info("Keywords: %s | Location: %s", query.keywords, query.location)

    records = remove_duplicates(crawl(find_urls(query.phrases)))
    relevant = score_pages(records, query)
    log.info("%d pages extracted, %d relevant", len(records), len(relevant))

    save_records(query.text, relevant, config.DB_PATH)
    results = best_per_site(relevant)
    export_json(results, config.DATA_DIR)
    export_csv(results, config.DATA_DIR)
    show_results(results)


if __name__ == "__main__":
    main()
