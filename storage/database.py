import hashlib
import os
import sqlite3
from contextlib import closing
from dataclasses import astuple, fields

from models import PageRecord

COLUMNS = [f.name for f in fields(PageRecord)]


def is_valid(record):
    return record.url.startswith("http") and bool(record.text.strip())


def remove_duplicates(records):
    """Drops invalid pages and pages whose text is identical to an earlier one."""
    seen, unique = set(), []
    for record in records:
        digest = hashlib.sha256(record.text.encode()).hexdigest()
        if is_valid(record) and digest not in seen:
            seen.add(digest)
            unique.append(record)
    return unique


def save_records(query_text, records, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(f"CREATE TABLE IF NOT EXISTS pages (query, {', '.join(COLUMNS)}, "
                   "PRIMARY KEY (query, url))")
        marks = ", ".join("?" * (len(COLUMNS) + 1))
        db.executemany(f"INSERT OR REPLACE INTO pages (query, {', '.join(COLUMNS)}) VALUES ({marks})",
                       [(query_text, *astuple(record)) for record in records])
