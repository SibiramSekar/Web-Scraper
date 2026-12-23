import re

import spacy

from models import SearchQuery

nlp = spacy.load("en_core_web_sm")

# words that describe the request itself, not the thing being searched for
REQUEST_WORDS = {"find", "search", "show", "list", "get", "give", "company", "firm",
                 "business", "provide", "offer", "sell"}


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip().rstrip(".?!")


def find_location(doc):
    places = [ent.text for ent in doc.ents if ent.label_ in ("GPE", "LOC")]
    if places:
        return places[0]
    match = re.search(r"\b(?:in|near) ([A-Za-z ]+)$", doc.text)  # fallback
    return match.group(1).strip() if match else ""


def find_keywords(doc, location):
    location_words = location.lower().split()
    keywords = []
    for token in doc:
        word = token.lemma_.lower()
        if token.is_stop or token.is_punct or token.is_space:
            continue
        if word in REQUEST_WORDS or token.lower_ in location_words:
            continue
        if word not in keywords:
            keywords.append(word)
    return keywords


def parse_query(text):
    doc = nlp(clean_text(text))
    location = find_location(doc)
    return SearchQuery(text=doc.text, keywords=find_keywords(doc, location), location=location)
