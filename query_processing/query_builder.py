import config

# add your own terms here, including local-language ones
SYNONYMS = {
    "industrial automation": ["factory automation", "Industrieautomation", "Automatisierungstechnik"],
    "solar energy": ["photovoltaic", "Solartechnik"],
    "software development": ["software engineering", "Softwareentwicklung"],
}


def find_synonyms(keywords):
    topic = " ".join(keywords)
    found = []
    for term, synonyms in SYNONYMS.items():
        if term in topic:
            found.extend(synonyms)
    return found


def make_phrases(topics, location):
    phrases = []
    for role in ("companies", "suppliers"):
        for topic in topics:
            phrases.append(f"{topic} {role} {location}".strip())
    return phrases[:config.MAX_SEARCHES]


def build_query(query):
    query.synonyms = find_synonyms(query.keywords)
    topics = [" ".join(query.keywords)] + query.synonyms
    query.phrases = make_phrases(topics, query.location)
    return query
