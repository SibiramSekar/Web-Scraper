import os

from dotenv import load_dotenv

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
RESULTS_PER_SEARCH = 5
MAX_SEARCHES = 6          # each basic search uses 1 Tavily credit

MAX_PAGES = 60            # total pages per run
MAX_PAGES_PER_SITE = 4
MAX_DEPTH = 1             # 0 = only search results, 1 = plus their internal links
DELAY_SECONDS = 1.0       # minimum gap between requests to one site
TIMEOUT_SECONDS = 10
RETRIES = 2
USER_AGENT = "WebDiscoveryBot/0.1"

BLOCKED_DOMAINS = ["linkedin.com", "facebook.com", "instagram.com", "youtube.com",
                   "x.com", "wikipedia.org", "amazon.com"]

RELEVANCE_THRESHOLD = 0.35
TFIDF_WEIGHT = 0.6
KEYWORD_WEIGHT = 0.3
LOCATION_WEIGHT = 0.1

DATA_DIR = "data"
DB_PATH = "data/results.db"
