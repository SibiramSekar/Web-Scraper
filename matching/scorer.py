import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config

LOCATION_ALIASES = {"germany": ["germany", "deutschland", "german"]}


def has_word(word, text):
    return re.search(rf"\b{re.escape(word.lower())}(s|es)?\b", text) is not None


def keyword_score(query, text):
    if any(has_word(synonym, text) for synonym in query.synonyms):
        return 1.0
    if not query.keywords:
        return 0.0
    return sum(has_word(word, text) for word in query.keywords) / len(query.keywords)


def location_score(query, text, domain):
    if not query.location:
        return 0.0
    place = query.location.lower()
    names = LOCATION_ALIASES.get(place, [place])
    german_site = place == "germany" and domain.endswith(".de")
    return 1.0 if german_site or any(has_word(name, text) for name in names) else 0.0


def tfidf_scores(query_text, documents):
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform([query_text] + documents)
    return cosine_similarity(matrix[0:1], matrix[1:])[0]


def score_pages(records, query):
    """Scores every page and returns only the relevant ones, best first."""
    if not records:
        return []
    documents = [f"{r.title} {r.description} {r.text}".lower() for r in records]
    query_text = " ".join(query.keywords + query.synonyms)
    similarities = tfidf_scores(query_text, documents)

    relevant = []
    for record, document, similarity in zip(records, documents, similarities):
        keywords = keyword_score(query, document)
        location = location_score(query, document, record.domain)
        record.score = round(float(config.TFIDF_WEIGHT * similarity
                                   + config.KEYWORD_WEIGHT * keywords
                                   + config.LOCATION_WEIGHT * location), 3)
        if keywords > 0 and record.score >= config.RELEVANCE_THRESHOLD:
            relevant.append(record)
    return sorted(relevant, key=lambda r: r.score, reverse=True)


def best_per_site(records):
    """Keeps the top page of each domain. Expects records sorted by score."""
    best = {}
    for record in records:
        best.setdefault(record.domain, record)
    return list(best.values())
