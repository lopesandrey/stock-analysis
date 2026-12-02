"""
News search service to contextualize stock analysis.
3 sources: yfinance, DuckDuckGo Search, Google News RSS.
2h cache. Search NEVER blocks the API — uses cache or returns None.
"""

import time
import threading
import urllib.parse
from datetime import datetime
from typing import Dict, List, Optional


# Cache: key -> (timestamp, data)
_cache: Dict[str, tuple] = {}
NEWS_CACHE_TTL = 7200  # 2 hours

# Track background fetches to avoid duplicate threads
_fetching: set = set()
_fetching_lock = threading.Lock()


def _fetch_yfinance_news(ticker: str) -> List[Dict]:
    """Busca noticias via yfinance."""
    try:
        import yfinance as yf

        stock = yf.Ticker(ticker + ".SA")
        news = stock.news
        if not news:
            return []

        articles = []
        for item in news[:5]:
            published = item.get("providerPublishTime")
            date_str = ""
            if published:
                try:
                    date_str = datetime.fromtimestamp(published).isoformat()
                except Exception:
                    date_str = str(published)

            articles.append({
                "title": item.get("title", ""),
                "source": item.get("publisher", "Yahoo Finance"),
                "date": date_str,
                "snippet": item.get("title", ""),
                "url": item.get("link", ""),
            })

        return articles
    except Exception as e:
        print(f"[NewsService] Erro yfinance news para {ticker}: {e}")
        return []


def _fetch_duckduckgo_news(ticker: str, company_name: str = "") -> List[Dict]:
    """Busca noticias via DuckDuckGo Search."""
    try:
        from duckduckgo_search import DDGS

        query = f"{ticker} acoes B3 {company_name}".strip()
        results = DDGS().news(query, max_results=5, timelimit="w")
        if not results:
            return []

        articles = []
        for item in results:
            articles.append({
                "title": item.get("title", ""),
                "source": item.get("source", "DuckDuckGo"),
                "date": item.get("date", ""),
                "snippet": item.get("body", ""),
                "url": item.get("url", ""),
            })

        return articles
    except Exception as e:
        print(f"[NewsService] Erro DuckDuckGo news para {ticker}: {e}")
        return []


def _fetch_google_rss_news(company_name: str) -> List[Dict]:
    """Busca noticias via Google News RSS."""
    try:
        import feedparser

        query = urllib.parse.quote(f"{company_name} acoes")
        url = f"https://news.google.com/rss/search?q={query}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
        feed = feedparser.parse(url)

        if not feed.entries:
            return []

        articles = []
        for entry in feed.entries[:5]:
            source_title = ""
            if hasattr(entry, "source") and hasattr(entry.source, "title"):
                source_title = entry.source.title

            articles.append({
                "title": entry.get("title", ""),
                "source": source_title or "Google News",
                "date": entry.get("published", ""),
                "snippet": entry.get("summary", ""),
                "url": entry.get("link", ""),
            })

        return articles
    except Exception as e:
        print(f"[NewsService] Erro Google RSS news para {company_name}: {e}")
        return []


def _deduplicate_and_rank(articles: List[Dict]) -> List[Dict]:
    """Remove duplicates by title similarity and sort by date."""
    if not articles:
        return []

    seen: List[Dict] = []
    for article in articles:
        title = article.get("title", "").lower()
        title_words = set(title.split())

        is_duplicate = False
        for existing in seen:
            existing_words = set(existing.get("title", "").lower().split())
            if not title_words or not existing_words:
                continue
            overlap = len(title_words & existing_words)
            max_len = max(len(title_words), len(existing_words))
            if max_len > 0 and overlap / max_len > 0.7:
                is_duplicate = True
                break

        if not is_duplicate and title:
            seen.append(article)

    # Sort by date (most recent first) - best effort
    def sort_key(a: Dict) -> str:
        return a.get("date", "") or ""

    seen.sort(key=sort_key, reverse=True)

    return seen[:8]


def _fetch_and_cache(ticker: str, company_name: str = ""):
    """Fetch news in the background and save to cache."""
    cache_key = f"news_{ticker}"
    try:
        all_articles: List[Dict] = []
        sources_used: List[str] = []

        yf_articles = _fetch_yfinance_news(ticker)
        if yf_articles:
            all_articles.extend(yf_articles)
            sources_used.append("yfinance")

        ddg_articles = _fetch_duckduckgo_news(ticker, company_name)
        if ddg_articles:
            all_articles.extend(ddg_articles)
            sources_used.append("DuckDuckGo")

        if company_name:
            rss_articles = _fetch_google_rss_news(company_name)
            if rss_articles:
                all_articles.extend(rss_articles)
                sources_used.append("Google News RSS")

        final_articles = _deduplicate_and_rank(all_articles)

        result = {
            "articles": final_articles,
            "sources_used": sources_used,
            "fetched_at": datetime.now().isoformat(),
            "article_count": len(final_articles),
        }

        _cache[cache_key] = (time.time(), result)
    except Exception as e:
        print(f"[NewsService] Erro background fetch para {ticker}: {e}")
    finally:
        with _fetching_lock:
            _fetching.discard(cache_key)


def get_stock_news(ticker: str, company_name: str = "") -> Optional[Dict]:
    """
    Return news from cache if available. NEVER blocks.
    If cache is empty/expired, triggers a background search for the next call.
    """
    ticker = ticker.upper()
    cache_key = f"news_{ticker}"

    # Return cache if valid
    if cache_key in _cache:
        cached_ts, cached_data = _cache[cache_key]
        if time.time() - cached_ts < NEWS_CACHE_TTL:
            return cached_data

    # Cache expired or missing — trigger background fetch
    with _fetching_lock:
        if cache_key not in _fetching:
            _fetching.add(cache_key)
            thread = threading.Thread(
                target=_fetch_and_cache,
                args=(ticker, company_name),
                daemon=True,
            )
            thread.start()

    # Return expired cache if it exists (better than nothing)
    if cache_key in _cache:
        _, cached_data = _cache[cache_key]
        return cached_data

    return None
