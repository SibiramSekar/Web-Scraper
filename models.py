from dataclasses import dataclass, field


@dataclass
class SearchQuery:
    text: str
    keywords: list[str]
    location: str
    synonyms: list[str] = field(default_factory=list)
    phrases: list[str] = field(default_factory=list)


@dataclass
class PageRecord:
    url: str
    domain: str
    title: str
    description: str
    text: str
    fetched_at: str
    score: float = 0.0
