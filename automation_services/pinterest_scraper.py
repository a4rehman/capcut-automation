"""Discovery helper that returns source links without copying media."""

from urllib.parse import quote_plus


def pinterest_search_url(keyword: str) -> str:
    clean = keyword.strip()
    if not clean:
        raise ValueError("A search keyword is required.")
    return f"https://www.pinterest.com/search/pins/?q={quote_plus(clean)}"
