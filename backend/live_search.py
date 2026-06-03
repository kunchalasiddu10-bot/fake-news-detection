import urllib.request
import urllib.parse
import json
import re
import time

# ============================================================
# Live News Search Engine
# Supports: NewsAPI.org (with free API key)
#           Fallback: GNews API (free tier)
#           Fallback: Bing News RSS (no key required)
# ============================================================

NEWSAPI_KEY = ""   # Paste your NewsAPI.org key here (free signup)
GNEWS_KEY = ""     # Optional: GNews.io free key

def search_live_news(query, max_results=5):
    """
    Search for live, real-world news articles that match the query.
    Tries multiple sources automatically, with fallbacks.
    Returns a list of article dicts with: title, source, url, description, published_at
    """
    articles = []

    # Strategy 1: NewsAPI.org
    if NEWSAPI_KEY:
        articles = _search_newsapi(query, NEWSAPI_KEY, max_results)
        if articles:
            print(f"[INFO] Live search via NewsAPI: {len(articles)} results found.")
            return articles

    # Strategy 2: GNews API
    if GNEWS_KEY:
        articles = _search_gnews(query, GNEWS_KEY, max_results)
        if articles:
            print(f"[INFO] Live search via GNews: {len(articles)} results found.")
            return articles

    # Strategy 3: Bing News RSS (no API key required)
    articles = _search_bing_rss(query, max_results)
    if articles:
        print(f"[INFO] Live search via Bing RSS: {len(articles)} results found.")
        return articles

    print("[WARNING] No live news sources available or no results returned.")
    return []


def _search_newsapi(query, api_key, max_results=5):
    """Search NewsAPI.org for live news articles."""
    try:
        encoded_query = urllib.parse.quote(query)
        url = (
            f"https://newsapi.org/v2/everything"
            f"?q={encoded_query}"
            f"&language=en"
            f"&sortBy=publishedAt"
            f"&pageSize={max_results}"
            f"&apiKey={api_key}"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "VeritasAI/1.0"})
        with urllib.request.urlopen(req, timeout=8) as res:
            data = json.loads(res.read().decode("utf-8"))
            if data.get("status") != "ok":
                print(f"[WARNING] NewsAPI error: {data.get('message')}")
                return []
            return [
                {
                    "title": a.get("title", ""),
                    "source": a.get("source", {}).get("name", "Unknown"),
                    "url": a.get("url", ""),
                    "description": a.get("description", "") or "",
                    "published_at": a.get("publishedAt", ""),
                    "search_engine": "NewsAPI"
                }
                for a in data.get("articles", [])[:max_results]
                if a.get("title") and "[Removed]" not in a.get("title", "")
            ]
    except Exception as e:
        print(f"[ERROR] NewsAPI search failed: {e}")
        return []


def _search_gnews(query, api_key, max_results=5):
    """Search GNews.io for live news articles."""
    try:
        encoded_query = urllib.parse.quote(query)
        url = (
            f"https://gnews.io/api/v4/search"
            f"?q={encoded_query}"
            f"&lang=en"
            f"&max={max_results}"
            f"&token={api_key}"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "VeritasAI/1.0"})
        with urllib.request.urlopen(req, timeout=8) as res:
            data = json.loads(res.read().decode("utf-8"))
            return [
                {
                    "title": a.get("title", ""),
                    "source": a.get("source", {}).get("name", "Unknown"),
                    "url": a.get("url", ""),
                    "description": a.get("description", "") or "",
                    "published_at": a.get("publishedAt", ""),
                    "search_engine": "GNews"
                }
                for a in data.get("articles", [])[:max_results]
                if a.get("title")
            ]
    except Exception as e:
        print(f"[ERROR] GNews search failed: {e}")
        return []


def _search_bing_rss(query, max_results=5):
    """
    Search Bing News using their public RSS feed — no API key required.
    """
    try:
        encoded_query = urllib.parse.quote(query)
        rss_url = f"https://www.bing.com/news/search?q={encoded_query}&format=RSS"
        req = urllib.request.Request(
            rss_url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; VeritasAI/1.0; news aggregator)"
            }
        )
        with urllib.request.urlopen(req, timeout=8) as res:
            xml = res.read().decode("utf-8")
            
            # Parse RSS XML using regex (no external XML parser)
            items = re.findall(r"<item>(.*?)</item>", xml, re.DOTALL)
            results = []
            for item in items[:max_results]:
                title_match = re.search(r"<title><!\[CDATA\[(.*?)\]\]></title>", item) or re.search(r"<title>(.*?)</title>", item)
                link_match = re.search(r"<link>(.*?)</link>", item) or re.search(r"<news:url>(.*?)</news:url>", item)
                desc_match = re.search(r"<description><!\[CDATA\[(.*?)\]\]></description>", item, re.DOTALL) or re.search(r"<description>(.*?)</description>", item, re.DOTALL)
                date_match = re.search(r"<pubDate>(.*?)</pubDate>", item)
                provider_match = re.search(r"<news:name>(.*?)</news:name>", item)

                title = title_match.group(1).strip() if title_match else "Unknown Title"
                url = link_match.group(1).strip() if link_match else ""
                description = re.sub(r"<[^>]+>", "", desc_match.group(1)).strip() if desc_match else ""
                published_at = date_match.group(1).strip() if date_match else ""
                source = provider_match.group(1).strip() if provider_match else _extract_domain(url)

                if title and url:
                    results.append({
                        "title": title,
                        "source": source,
                        "url": url,
                        "description": description[:200],
                        "published_at": published_at,
                        "search_engine": "Bing RSS"
                    })
            return results
    except Exception as e:
        print(f"[ERROR] Bing RSS search failed: {e}")
        return []


def _extract_domain(url):
    """Extract the domain name from a URL string."""
    match = re.search(r"(?:https?://)?(?:www\.)?([^/\s]+)", url)
    return match.group(1) if match else "Unknown Source"
